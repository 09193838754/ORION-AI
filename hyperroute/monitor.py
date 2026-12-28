"""Read-only, repeated-sample Arbitrum RPC health probe.

This measures public read endpoints only. It never signs or broadcasts transactions.
"""
from __future__ import annotations

import json
import math
import os
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

CHAIN_ID = 42161
SAMPLE_COUNT = 5
DEFAULT_URLS = [
    "https://arb1.arbitrum.io/rpc",
    "https://arbitrum-one-rpc.publicnode.com",
    "https://public.1rpc.io/arb",
]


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


def percentile(values: list[float], fraction: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(fraction * len(ordered)) - 1))
    return round(ordered[index], 2)


def probe(url: str, sample_count: int = SAMPLE_COUNT) -> dict:
    samples: list[dict] = []
    errors: list[str] = []
    for _ in range(sample_count):
        started = time.monotonic()
        try:
            chain = int(str(rpc(url, "eth_chainId")), 16)
            block = int(str(rpc(url, "eth_blockNumber")), 16)
            gas = int(str(rpc(url, "eth_gasPrice")), 16)
            elapsed = round((time.monotonic() - started) * 1000, 2)
            if chain != CHAIN_ID:
                errors.append(f"wrong_chain:{chain}")
                continue
            samples.append({
                "block_number": block,
                "gas_price_wei": gas,
                "latency_ms": elapsed,
            })
        except Exception as exc:
            errors.append(f"{type(exc).__name__}: {exc}")

    latencies = [item["latency_ms"] for item in samples]
    blocks = [item["block_number"] for item in samples]
    success_rate = len(samples) / sample_count if sample_count else 0.0
    return {
        "url": url,
        "ok": bool(samples) and success_rate >= 0.8,
        "chain_id": CHAIN_ID if samples else None,
        "samples_requested": sample_count,
        "samples_succeeded": len(samples),
        "success_rate": round(success_rate, 4),
        "latest_block": max(blocks) if blocks else None,
        "gas_price_wei_latest": samples[-1]["gas_price_wei"] if samples else None,
        "latency_median_ms": percentile(latencies, 0.5),
        "latency_p95_ms": percentile(latencies, 0.95),
        "latency_min_ms": min(latencies) if latencies else None,
        "latency_max_ms": max(latencies) if latencies else None,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "errors": errors[:sample_count],
    }


def main() -> int:
    configured = os.getenv("HYPERROUTE_READ_RPC_URLS", "")
    urls = [u.strip() for u in configured.split(",") if u.strip()] or DEFAULT_URLS
    results = [probe(url) for url in urls]
    available_blocks = [
        item["latest_block"] for item in results if item["latest_block"] is not None
    ]
    reference_block = max(available_blocks) if available_blocks else None
    for item in results:
        block = item["latest_block"]
        item["head_lag_blocks"] = (
            reference_block - block
            if reference_block is not None and block is not None else None
        )

    report = {
        "service": "AEGIS HyperRoute read-only monitor",
        "chain": "Arbitrum One",
        "chain_id": CHAIN_ID,
        "mode": "READ_ONLY_NO_SIGNING_NO_BROADCAST",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "sample_count_per_endpoint": SAMPLE_COUNT,
        "results": results,
        "healthy_routes": sum(1 for item in results if item["ok"]),
        "reference_block": reference_block,
        "limitations": [
            "Public endpoints are shared and may be rate-limited.",
            "Measurements describe this runner and sampling window only.",
            "This is not an SLA and does not predict transaction inclusion or finality.",
        ],
    }
    Path("hyperroute-health.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, indent=2))
    return 0 if report["healthy_routes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
