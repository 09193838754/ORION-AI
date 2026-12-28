#!/usr/bin/env python3
"""Import a CoinGecko token list as unapproved AEGIS review candidates.

The importer never approves tokens. A human must verify each contract against
authoritative chain/project documentation before approving it for scanning.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_BYTES = 5 * 1024 * 1024
MAX_TOKENS = 10000
ALLOWED_HOST = "tokens.coingecko.com"
ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")


class RegistryImportError(ValueError):
    pass


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise RegistryImportError("duplicate JSON key in token list")
        result[key] = value
    return result


def _approved_host_url(url):
    try:
        parsed = urlsplit(url)
        return (
            parsed.scheme == "https"
            and parsed.hostname == ALLOWED_HOST
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )
    except (TypeError, ValueError):
        return False


class _ApprovedRedirectHandler(HTTPRedirectHandler):
    """Reject an unapproved redirect target before urllib makes that request."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _approved_host_url(newurl):
            raise RegistryImportError(
                "redirect target must remain on approved HTTPS host tokens.coingecko.com"
            )
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def import_token_list(url, chain_id):
    if not isinstance(url, str) or not _approved_host_url(url):
        raise RegistryImportError(
            "token-list URL must use the approved HTTPS host tokens.coingecko.com"
        )
    if not isinstance(chain_id, int) or isinstance(chain_id, bool) or chain_id <= 0:
        raise RegistryImportError("chain_id must be a positive integer")

    request = Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "AEGIS-TokenRegistry/0.1",
        },
    )
    opener = build_opener(_ApprovedRedirectHandler())
    with opener.open(request, timeout=20) as response:
        final_url = response.geturl()
        if not _approved_host_url(final_url):
            raise RegistryImportError(
                "token-list redirect must remain on the approved HTTPS host"
            )
        raw = response.read(MAX_BYTES + 1)

    if len(raw) > MAX_BYTES:
        raise RegistryImportError("token list exceeds 5 MiB limit")
    try:
        document = json.loads(
            raw.decode("utf-8"), object_pairs_hook=_unique_object
        )
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise RegistryImportError("token list is not valid UTF-8 JSON") from None

    if not isinstance(document, dict) or not isinstance(document.get("tokens"), list):
        raise RegistryImportError("token list must contain a tokens array")
    if len(document["tokens"]) > MAX_TOKENS:
        raise RegistryImportError("token list exceeds 10,000 entries")

    source_digest = hashlib.sha256(raw).hexdigest()
    candidates = []
    seen = set()
    for item in document["tokens"]:
        if not isinstance(item, dict) or item.get("chainId") != chain_id:
            continue
        address = item.get("address")
        symbol = item.get("symbol")
        decimals = item.get("decimals")
        if (
            not isinstance(address, str)
            or not ADDRESS.fullmatch(address)
            or not isinstance(symbol, str)
            or not symbol.strip()
            or len(symbol) > 32
            or not isinstance(decimals, int)
            or isinstance(decimals, bool)
            or decimals < 0
            or decimals > 36
        ):
            continue
        key = address.lower()
        if key in seen:
            continue
        seen.add(key)
        candidates.append(
            {
                "chain_id": chain_id,
                "address": address,
                "symbol": symbol.strip(),
                "decimals": decimals,
                "source_url": final_url,
                "checked_on": datetime.now(timezone.utc).date().isoformat(),
                "approved": False,
                "review_status": "PENDING_HUMAN_VERIFICATION",
                "source_sha256": source_digest,
            }
        )

    return {
        "chain_id": chain_id,
        "source_url": final_url,
        "source_sha256": source_digest,
        "imported_at": datetime.now(timezone.utc).isoformat(),
        "candidate_count": len(candidates),
        "token_registry": candidates,
        "safety": (
            "All entries are unapproved discovery candidates. Verify each "
            "address from authoritative chain/project documentation before "
            "manual approval. No token is automatically trusted."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True, help="CoinGecko HTTPS token-list JSON URL")
    parser.add_argument("--chain-id", required=True, type=int)
    parser.add_argument("--out", default="token-registry-candidates.json")
    args = parser.parse_args()
    try:
        result = import_token_list(args.url, args.chain_id)
        Path(args.out).write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(
            json.dumps(
                {
                    "out": args.out,
                    "candidate_count": result["candidate_count"],
                    "source_sha256": result["source_sha256"],
                },
                indent=2,
            )
        )
        return 0
    except (OSError, RegistryImportError) as exc:
        print("import error: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
