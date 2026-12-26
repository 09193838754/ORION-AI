#!/usr/bin/env python3
"""Read-only Arbitrum RPC route quote. Never signs or broadcasts transactions."""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import statistics
import time
import urllib.request
from typing import Any

DEFAULT_RPC = "https://arb1.arbitrum.io/rpc"
CHAIN_ID = "0xa4b1"  # 42161


def rpc(url: str, method: str, params: list[Any], timeout: float = 4.0) -> Any:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        payload = json.loads(response.read().decode())
    if "error" in payload:
        raise RuntimeError(str(payload["error"]))
    return payload["result"]


def probe(url: str, call: dict[str, str] | None = None) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        chain_id = rpc(url, "eth_chainId", [])
        if chain_id.lower() != CHAIN_ID:
            raise ValueError(f"wrong chain id: {chain_id}")
        block = int(rpc(url, "eth_blockNumber", []), 16)
        gas_price = int(rpc(url, "eth_gasPrice", []), 16)
        gas_limit = None
        if call:
            gas_limit = int(rpc(url, "eth_estimateGas", [call]), 16)
        return {
            "url": url,
            "ok": True,
            "chain_id": int(chain_id, 16),
            "head_block": block,
            "latency_ms": round((time.perf_counter() - started) * 1000, 1),
            "gas_price_wei": gas_price,
            "estimated_gas_limit": gas_limit,
            "estimated_execution_cost_eth": (
                round(gas_price * gas_limit / 10**18, 8) if gas_limit is not None else None
            ),
        }
    except Exception as exc:
        return {
            "url": url,
            "ok": False,
            "latency_ms": round((time.perf_counter() - started) * 1000, 1),
            "error": str(exc)[:240],
        }


def quote(urls: list[str], call: dict[str, str] | None = None) -> dict[str, Any]:
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(8, len(urls))) as pool:
        results = list(pool.map(lambda u: probe(u, call), urls))
    healthy = [r for r in results if r["ok"]]
    if not healthy:
        return {"network": "Arbitrum One", "status": "NO_HEALTHY_ROUTE", "routes": results}
    freshest = max(r["head_block"] for r in healthy)
    for route in healthy:
        route["head_lag_blocks"] = freshest - route["head_block"]
        route["rank_score"] = (
            route["latency_ms"] + route["head_lag_blocks"] * 1000
        )
    healthy.sort(key=lambda r: r["rank_score"])
    return {
        "network": "Arbitrum One",
        "chain_id": 42161,
        "mode": "READ_ONLY_QUOTE",
        "best_observed_route": healthy[0]["url"],
        "warning": "Estimate only: this tool does not sign, submit, accelerate, or guarantee inclusion/finality.",
        "routes": healthy + [r for r in results if not r["ok"]],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rpc", action="append", default=[], help="RPC URL; repeat to compare endpoints")
    parser.add_argument("--to", help="Optional destination address for eth_estimateGas")
    parser.add_argument("--data", default="0x", help="Optional calldata for eth_estimateGas")
    args = parser.parse_args()
    urls = args.rpc or [u.strip() for u in os.getenv("AEGIS_ARBITRUM_RPCS", DEFAULT_RPC).split(",") if u.strip()]
    call = {"to": args.to, "data": args.data} if args.to else None
    print(json.dumps(quote(urls, call), indent=2))


if __name__ == "__main__":
    main()
