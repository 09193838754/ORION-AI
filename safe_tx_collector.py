#!/usr/bin/env python3
"""Read-only Safe Transaction Service collector for AEGIS (Arbitrum One).

Fetches public, indexed Safe transaction records only. It never submits,
signs, queues, or modifies Safe transactions. Raw API records are preserved;
they are not treated as independently verified on-chain receipts.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

CHAIN_ID = 42161
BASE_URL = "https://api.safe.global/tx-service/arb1"
ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
USER_AGENT = "AEGIS-SafeEvidenceCollector/0.1"


class SafeServiceError(RuntimeError):
    pass


def _validate_base(base_url: str) -> str:
    parsed = urlparse(base_url)
    if parsed.scheme != "https" or parsed.hostname != "api.safe.global":
        raise SafeServiceError("Only the official HTTPS api.safe.global host is allowed")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise SafeServiceError("Base URL must not contain credentials, query, or fragment")
    expected_prefix = "/tx-service/arb1"
    if parsed.path.rstrip("/") != expected_prefix:
        raise SafeServiceError("Only the Arbitrum One Safe Transaction Service base path is allowed")
    return base_url.rstrip("/")


def _safe_next_url(current_url: str, next_value: str | None, base_url: str) -> str | None:
    if not next_value:
        return None
    candidate = urljoin(current_url, next_value)
    parsed = urlparse(candidate)
    base = urlparse(base_url)
    if (parsed.scheme != "https" or parsed.hostname != base.hostname
            or parsed.port != base.port or parsed.username or parsed.password
            or not parsed.path.startswith(base.path + "/")
            or parsed.fragment):
        raise SafeServiceError("Safe API pagination URL escaped the approved HTTPS API path")
    return candidate


def get_json(url: str, timeout: int = 20) -> dict:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "api.safe.global":
        raise SafeServiceError("Refusing non-approved API URL")
    request = Request(url, headers={
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }, method="GET")
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        if exc.code == 451:
            raise SafeServiceError("Safe service reports this Safe is unavailable for legal reasons (HTTP 451)") from exc
        raise SafeServiceError(f"Safe API returned HTTP {exc.code}") from exc
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        raise SafeServiceError(f"Safe API request failed: {type(exc).__name__}") from exc
    if not isinstance(payload, dict):
        raise SafeServiceError("Safe API returned a non-object JSON response")
    return payload


def collect_safe_transactions(
    safe_address: str,
    *,
    base_url: str = BASE_URL,
    limit: int = 100,
    max_pages: int = 5,
    fetch=get_json,
) -> dict:
    """Collect executed transactions with bounded, same-host pagination."""
    base_url = _validate_base(base_url)
    if not ADDRESS_RE.fullmatch(safe_address):
        raise ValueError("safe_address must be a 20-byte EVM address")
    if not 1 <= limit <= 100:
        raise ValueError("limit must be between 1 and 100")
    if not 1 <= max_pages <= 10:
        raise ValueError("max_pages must be between 1 and 10")

    address = safe_address.lower()
    current = f"{base_url}/api/v2/safes/{address}/all-transactions/?limit={limit}&ordering=-timestamp"
    records = []
    pages = []
    advertised_count = None
    has_more_pages = False

    for page_number in range(1, max_pages + 1):
        payload = fetch(current)
        results = payload.get("results")
        if not isinstance(results, list) or any(not isinstance(x, dict) for x in results):
            raise SafeServiceError("Safe API response omitted a valid results array")
        count = payload.get("count")
        if count is not None and (not isinstance(count, int) or count < 0):
            raise SafeServiceError("Safe API returned an invalid count")
        if advertised_count is None:
            advertised_count = count
        records.extend(results)
        pages.append({
            "page": page_number,
            "result_count": len(results),
            "advertised_total_count": count,
        })
        next_url = _safe_next_url(current, payload.get("next"), base_url)
        if not next_url:
            has_more_pages = False
            break
        has_more_pages = True
        current = next_url

    seen = set()
    unique = []
    for row in records:
        # A single transaction hash may legitimately have multiple indexed
        # transfer rows. Prefer Safe's transferId; otherwise fingerprint the
        # full canonical record so distinct rows are not collapsed.
        transfer_id = str(row.get("transferId") or row.get("transfer_id") or "")
        if transfer_id:
            record_identity = ("transfer", transfer_id.lower())
        else:
            canonical = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            record_identity = ("record", canonical)
        key = (
            str(row.get("tx_type") or "").upper(),
            str(row.get("transactionHash") or row.get("txHash") or "").lower(),
            str(row.get("safeTxHash") or "").lower(),
            record_identity,
        )
        if key not in seen:
            seen.add(key)
            unique.append(row)

    return {
        "product": "AEGIS Safe Evidence Collector",
        "version": "0.2.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source": {
            "provider": "Safe Transaction Service",
            "base_url": base_url,
            "endpoint": f"/api/v2/safes/{address}/all-transactions/",
            "chain_id": CHAIN_ID,
            "network": "Arbitrum One",
            "http_method": "GET",
            "pages_fetched": len(pages),
            "page_limit": limit,
            "max_pages": max_pages,
            "advertised_count_first_page": advertised_count,
            "page_metadata": pages,
            "pagination_truncated_by_max_pages": has_more_pages,
        },
        "safe_address": address,
        "read_only": True,
        "transaction_submitted": False,
        "wallet_access": False,
        "private_key_access": False,
        "raw_record_count": len(records),
        "deduplicated_record_count": len(unique),
        "records": records,
        "limitations": [
            "This is data indexed and served by Safe Transaction Service, not an independent RPC receipt verification.",
            "The endpoint returns executed transactions; it does not represent the pending proposal queue.",
            "API records can be delayed, incomplete, unavailable, or subject to provider indexing behavior.",
            "A Safe transaction record does not by itself prove valid DAO authorization, beneficiary entitlement, or accounting treatment.",
            "No token decimals or symbols are inferred; preserve raw API fields and verify token contracts separately.",
            "The service documents a pagination count caveat for transactions sharing the same transaction hash; raw API records are preserved without deduplication.",
            "No private keys, wallet signing, transaction submission, or state-changing API methods are used.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--safe", required=True, help="Safe address on Arbitrum One")
    parser.add_argument("--out", default="aegis-safe-transactions.json")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--max-pages", type=int, default=5)
    args = parser.parse_args()
    try:
        report = collect_safe_transactions(args.safe, limit=args.limit, max_pages=args.max_pages)
    except (SafeServiceError, ValueError) as exc:
        parser.error(str(exc))
    with open(args.out, "w", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({
        "output": args.out,
        "safe": report["safe_address"],
        "records": report["raw_record_count"],
        "pages": report["source"]["pages_fetched"],
        "read_only": report["read_only"],
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
