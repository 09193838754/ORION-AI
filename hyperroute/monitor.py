"""Read-only Arbitrum RPC health probe for scheduled GitHub Actions runs."""
from __future__ import annotations

import json
import os
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CHAIN_ID = 42161
DEFAULT_URLS = ["https://arb1.arbitrum.io/rpc"]


def rpc(url: str, method: str, timeout: float = 8.0) -> object:
    payload = json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": method, "params": []
    }).encode()
    request = urllib.request.Request(
        url, data=payload, headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        body = json.loads(response.read().decode())
    if "error" in body:
        raise RuntimeError(str(body["error"]))
    return body.get("result")


def probe(url: str) -> dict:
    started = time.monotonic()
    try:
        chain = int(str(rpc(url, "eth_chainId")), 16)
        block = int(str(rpc(url, "eth_blockNumber")), 16)
        gas = int(str(rpc(url, "eth_gasPrice")), 16)
        return {
            "url": url, "ok": chain == CHAIN_ID, "chain_id": chain,
            "block_number": block, "gas_price_wei": gas,
            "latency_ms": round((time.monotonic() - started) * 1000, 2),
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "error": None if chain == CHAIN_ID else "wrong_chain",
        }
    except Exception as exc:
        return {
            "url": url, "ok": False, "chain_id": None,
            "block_number": None, "gas_price_wei": None,
            "latency_ms": round((time.monotonic() - started) * 1000, 2),
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "error": f"{type(exc).__name__}: {exc}",
        }


def main() -> int:
    configured = os.getenv("HYPERROUTE_READ_RPC_URLS", "")
    urls = [u.strip() for u in configured.split(",") if u.strip()] or DEFAULT_URLS
    results = [probe(url) for url in urls]
    report = {
        "service": "AEGIS HyperRoute read-only monitor",
        "chain": "Arbitrum One", "chain_id": CHAIN_ID,
        "mode": "READ_ONLY_NO_SIGNING_NO_BROADCAST",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "results": results,
        "healthy_routes": sum(1 for item in results if item["ok"]),
    }
    Path("hyperroute-health.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 0 if report["healthy_routes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
