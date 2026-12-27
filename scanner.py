#!/usr/bin/env python3
"""AEGIS OmniScan: transparent, read-only discovery of public Web3 bounty/grant issues."""
from __future__ import annotations
import argparse, datetime as dt, json, os, re, sys, time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.github.com/search/issues"
QUERIES = [
    'is:issue is:open bounty blockchain',
    'is:issue is:open bounty web3',
    'is:issue is:open grant blockchain',
    'is:issue is:open "bug bounty" web3',
    'is:issue is:open "audit contest" smart contract',
    'is:issue is:open "retroactive grant" blockchain',
    'is:issue is:open hackathon prize web3',
    'is:issue is:open "ecosystem grant" crypto',
]
TERMS = re.compile(r"\b(bounty|bounties|reward|prize|grant|funding|paid)\b", re.I)
AMOUNT = re.compile(r"(?i)(?:\$\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?(?:USDC|USDT|ETH|BTC|USD))")
def fetch(query: str, token: str | None) -> list[dict]:
    params = urlencode({"q": query, "per_page": 100, "sort": "updated", "order": "desc"})
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "AEGIS-OmniScan/0.1"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = Request(f"{API}?{params}", headers=headers)
    last_error = None
    for attempt in range(3):
        try:
            with urlopen(req, timeout=25) as response:
                payload = json.loads(response.read().decode("utf-8"))
            return payload.get("items", [])
        except HTTPError as exc:
            last_error = exc
            # GitHub search quota exhaustion is account/IP-wide: stop immediately.
            if exc.code == 403 and ("rate limit" in str(exc).lower() or exc.headers.get("X-RateLimit-Remaining") == "0"):
                raise
            # Retry only transient server responses; do not waste quota retrying 403/429.
            if exc.code not in {500, 502, 503, 504} or attempt == 2:
                raise
            retry_after = exc.headers.get("Retry-After")
            delay = min(int(retry_after), 10) if retry_after and retry_after.isdigit() else 2 ** attempt
            time.sleep(delay)
        except (URLError, TimeoutError) as exc:
            last_error = exc
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    raise last_error or RuntimeError("GitHub issue search failed after retries")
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
        elif age <= 45: points += 0; evidence.append("updated within 45 days")
        else: evidence.append("older lead; recheck status")
    except Exception:
        evidence.append("update time unavailable")
    return min(points, 5), evidence
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="reports")
    args = parser.parse_args()
    token = os.getenv("GITHUB_TOKEN")
    now = dt.datetime.now(dt.timezone.utc)
    found: dict[str, dict] = {}
    errors = []
    for query in QUERIES:
        try:
            for item in fetch(query, token):
                url = item.get("html_url")
                if not url or item.get("state") != "open":
                    continue
                title = item.get("title") or ""
                body = item.get("body") or ""
                labels = [x.get("name", "") for x in item.get("labels", [])]
                if not TERMS.search(title + " " + body + " " + " ".join(labels)):
                    continue
                points, evidence = score(item, body, labels, now)
                found[url] = {
                    "title": title, "url": url,
                    "repository": (item.get("repository_url") or "").replace("https://api.github.com/repos/", ""),
                    "updated_at": item.get("updated_at"),
                    "created_at": item.get("created_at"),
                    "labels": labels,
                    "stated_amounts": AMOUNT.findall(title + " " + body)[:5],
                    "evidence_score_0_to_5": points,
                    "evidence": evidence,
                    "review_status": "UNVERIFIED_LEAD",
                    "verification_required": [
                        "confirm sponsor and official project identity",
                        "confirm funding and payout terms on the official source",
                        "check eligibility, deadline and acceptance criteria",
                        "estimate time, gas and other costs before participating",
                    ],
                }
        except (HTTPError, URLError, TimeoutError, ValueError) as exc:
            errors.append({"query": query, "error": str(exc)})
            if isinstance(exc, HTTPError) and exc.code in {403, 429}:
                # A shared search quota has been exhausted; further queries cannot help.
                break
        time.sleep(1)
    items = sorted(found.values(), key=lambda x: (x["evidence_score_0_to_5"], x["updated_at"] or ""), reverse=True)
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    report = {
        "product": "AEGIS OmniScan", "version": "0.1.0",
        "generated_at": now.isoformat(), "scope": "public GitHub issues; blockchain/Web3 bounty, reward and grant keywords",
        "coverage_warning": "Not all blockchains or opportunity types are covered. Results are unverified leads, not confirmed income.",
        "queries": QUERIES, "count": len(items), "errors": errors, "opportunities": items,
        "authentication": "token" if token else "anonymous",
        "rate_limit_policy": "stop remaining queries immediately after a 403/429 quota response",
    }
    (out / "opportunities.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# گزارش AEGIS OmniScan",
        f"- زمان تولید: {now.isoformat()}",
        f"- تعداد سرنخ‌های باز: {len(items)}",
        "- دامنه: فقط issueهای عمومی GitHub با کلیدواژه‌های bounty / reward / grant در حوزه بلاکچین و Web3.",
        "- هشدار: این موارد درآمد قطعی یا پرداخت تأییدشده نیستند؛ هر مورد باید در منبع رسمی بررسی شود.",
        "",
    ]
    for i, item in enumerate(items[:50], 1):
        lines += [f"## {i}. {item['title']}", f"- مخزن: {item['repository']}",
                  f"- امتیاز شواهد: {item['evidence_score_0_to_5']}/5",
                  f"- آخرین به‌روزرسانی: {item['updated_at']}",
                  f"- مبالغ ذکرشده (تأییدنشده): {', '.join(item['stated_amounts']) or 'ذکر نشده'}",
                  f"- لینک: {item['url']}",
                  f"- شواهد: {', '.join(item['evidence'])}", ""]
    if errors:
        lines += ["## خطاهای منابع", *[f"- {e['query']}: {e['error']}" for e in errors]]
    (out / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"AEGIS OmniScan: {len(items)} unverified leads; {len(errors)} query errors.")
    return 0
if __name__ == "__main__":
    sys.exit(main())
