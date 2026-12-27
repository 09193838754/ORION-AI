#!/usr/bin/env python3
"""AEGIS OmniScan: read-only multi-source discovery of public Web3 opportunities."""
from __future__ import annotations
import argparse, datetime as dt, json, os, re, sys, time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GITHUB_API = "https://api.github.com/search/issues"
SOURCES = {
    "immunefi": "https://immunefi.com/public-api/bounties.json",
    "rfpsear.ch": "https://api.rfpsear.ch/v1/opportunities",
}
QUERIES = [
    'is:issue is:open bounty blockchain',
    'is:issue is:open bounty web3',
    'is:issue is:open grant blockchain',
    'is:issue is:open "bug bounty" web3',
]
TERMS = re.compile(r"\b(bounty|bounties|reward|prize|grant|funding|paid|competition|contest|hackathon)\b", re.I)
AMOUNT = re.compile(r"(?i)(?:\$\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:USDC|USDT|ETH|BTC|USD))")

def read_json(url: str, token: str | None = None):
    headers = {"Accept": "application/json", "User-Agent": "AEGIS-OmniScan/0.2"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(url, headers=headers)
    with urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def extract_records(payload):
    """Accept common public-feed shapes without assuming one provider's envelope."""
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        for key in ("opportunities", "bounties", "programs", "data", "results", "items"):
            value = payload.get(key)
            if isinstance(value, list):
                return [x for x in value if isinstance(x, dict)]
            if isinstance(value, dict):
                nested = extract_records(value)
                if nested:
                    return nested
    return []

def first(record, *keys):
    for key in keys:
        value = record.get(key)
        if value not in (None, ""):
            return value
    return None

def normalize_record(record, source, now):
    title = str(first(record, "title", "name", "project", "program_name", "slug") or "")
    description = str(first(record, "description", "overview", "summary", "details") or "")
    url = first(record, "url", "link", "website", "program_url", "details_url")
    if isinstance(url, dict):
        url = url.get("url") or url.get("href")
    if not url and source == "immunefi":
        slug = first(record, "slug", "project_slug")
        if slug:
            url = "https://immunefi.com/bug-bounty/" + str(slug) + "/"
    if not url:
        url = first(record, "platform_url")
    text = title + " " + description
    if not title or not TERMS.search(text):
        # Immunefi entries are bounty programs even if the description omits the word.
        if source != "immunefi" or not title:
            return None
    status = str(first(record, "status", "state") or "listed").lower()
    if status in {"closed", "ended", "inactive", "archived", "cancelled", "canceled"}:
        return None
    amount = first(record, "max_bounty", "maximum_bounty", "max_reward", "reward", "award", "prize_pool", "amount")
    chain = first(record, "ecosystem", "chain", "network", "blockchain")
    updated = first(record, "updated_at", "updatedAt", "last_updated", "modified")
    return {
        "title": title, "url": str(url) if url else None, "source": source,
        "description": description[:1200], "status_as_reported": status,
        "stated_reward": amount, "ecosystem": chain,
        "updated_at": str(updated) if updated else None,
        "review_status": "UNVERIFIED_LEAD",
        "verification_required": [
            "verify current status and scope on the official program page",
            "confirm eligibility, KYC, deadlines and payout terms",
            "estimate skills, time, gas and other costs before participating"
        ]
    }

def score(item: dict, body: str, labels: list[str], now: dt.datetime) -> tuple[int, list[str]]:
    points, evidence = 0, []
    if any("bounty" in x or "reward" in x for x in labels):
        points += 2; evidence.append("explicit bounty/reward label")
    elif TERMS.search(" ".join(labels)):
        points += 1; evidence.append("funding-related label")
    if TERMS.search((item.get("title") or "") + " " + body):
        points += 1; evidence.append("funding keyword in title/body")
    if AMOUNT.search((item.get("title") or "") + " " + body):
        points += 1; evidence.append("amount-like text stated; not independently verified")
    try:
        updated = dt.datetime.fromisoformat(item["updated_at"].replace("Z", "+00:00"))
        age = (now - updated).total_seconds() / 86400
        if age <= 14: points += 1; evidence.append("updated within 14 days")
        elif age <= 45: evidence.append("updated within 45 days")
        else: evidence.append("older lead; recheck status")
    except Exception:
        evidence.append("update time unavailable")
    return min(points, 5), evidence

def github_leads(token, now):
    found, errors = {}, []
    for query in QUERIES:
        try:
            payload = read_json(GITHUB_API + "?" + urlencode({"q": query, "per_page": 50, "sort": "updated", "order": "desc"}), token)
            for item in payload.get("items", []):
                url = item.get("html_url")
                if not url or item.get("state") != "open":
                    continue
                title, body = item.get("title") or "", item.get("body") or ""
                labels = [x.get("name", "") for x in item.get("labels", [])]
                if not TERMS.search(title + " " + body + " " + " ".join(labels)):
                    continue
                points, evidence = score(item, body, labels, now)
                found[url] = {
                    "title": title, "url": url, "source": "GitHub Issues",
                    "repository": (item.get("repository_url") or "").replace("https://api.github.com/repos/", ""),
                    "updated_at": item.get("updated_at"), "stated_amounts": AMOUNT.findall(title + " " + body)[:5],
                    "evidence_score_0_to_5": points, "evidence": evidence,
                    "review_status": "UNVERIFIED_LEAD"
                }
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            errors.append({"query": query, "error": str(exc)})
            if isinstance(exc, HTTPError) and exc.code in {403, 429}:
                break
        time.sleep(0.5)
    return list(found.values()), errors

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="reports")
    args = parser.parse_args()
    now = dt.datetime.now(dt.timezone.utc)
    token = os.getenv("GITHUB_TOKEN")
    found, source_errors, source_counts = {}, [], {}
    # Independent public feeds: a GitHub search quota problem no longer blocks discovery.
    for source, endpoint in SOURCES.items():
        try:
            records = extract_records(read_json(endpoint))
            normalized = [normalize_record(row, source, now) for row in records]
            rows = [row for row in normalized if row]
            source_counts[source] = len(rows)
            for row in rows:
                key = row["url"] or (source + ":" + row["title"])
                found[key] = row
            if not records:
                source_errors.append({"source": source, "error": "feed returned no recognized records"})
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            source_errors.append({"source": source, "error": str(exc)})
    gh_rows, gh_errors = github_leads(token, now)
    source_counts["github_issues"] = len(gh_rows)
    for row in gh_rows:
        found[row["url"]] = row
    # GitHub rate-limit errors are warnings when another independent feed works.
    fatal_errors = source_errors if sum(source_counts.values()) == 0 else []
    warnings = source_errors + ([{"source": "github_issues", **e} for e in gh_errors])
    items = sorted(found.values(), key=lambda x: (x.get("source") != "immunefi", x.get("title", "").lower()))
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    report = {
        "product": "AEGIS OmniScan", "version": "0.2.0",
        "generated_at": now.isoformat(),
        "scope": "public Immunefi bounty catalog, RFPsear.ch opportunities feed, and GitHub issue search",
        "coverage_warning": "Partial public-feed coverage only. Results are unverified leads, not confirmed income or guaranteed eligibility.",
        "source_counts": source_counts, "count": len(items),
        "errors": fatal_errors, "warnings": warnings, "opportunities": items,
        "github_authentication": "token" if token else "anonymous",
        "resilience": "Independent public feeds continue when GitHub search quota is exhausted."
    }
    (out / "opportunities.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = ["# گزارش AEGIS OmniScan 0.2", f"- زمان: {now.isoformat()}",
             f"- سرنخ‌های یکتا: {len(items)}", "- منابع: Immunefi، RFPsear.ch، GitHub Issues",
             "- هشدار: سرنخ به معنی مشتری، پذیرش، واجدشرایط‌بودن یا درآمد نیست.", ""]
    for i, row in enumerate(items[:100], 1):
        lines += [f"## {i}. {row['title']}", f"- منبع: {row['source']}",
                  f"- شبکه/اکوسیستم: {row.get('ecosystem') or 'نامشخص'}",
                  f"- پاداش اعلامی: {row.get('stated_reward') or ', '.join(row.get('stated_amounts', [])) or 'نامشخص؛ بررسی منبع رسمی لازم است'}",
                  f"- وضعیت گزارش‌شده: {row.get('status_as_reported', 'open/unverified')}",
                  f"- لینک: {row.get('url') or 'لینک مستقیم در فید موجود نیست'}", ""]
    if warnings:
        lines += ["## هشدارهای منابع"] + [f"- {w.get('source', w.get('query'))}: {w['error']}" for w in warnings]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"AEGIS OmniScan 0.2: {len(items)} unverified leads; source counts={source_counts}; warnings={len(warnings)}")
    return 0 if not fatal_errors else 1

if __name__ == "__main__":
    sys.exit(main())
