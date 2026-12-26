"""Evidence-based, read-only route audit for Arbitrum One.

This produces an operator report from repeated RPC probes. It does not sign,
broadcast, collect fees, or claim that a route guarantees transaction inclusion.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from hyperroute.policy import RouteObservation, score_route
from hyperroute.quote import DEFAULT_RPC, probe


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(p * len(ordered)) - 1))
    return round(float(ordered[index]), 2)


def summarize_samples(url: str, samples: list[dict[str, Any]], reference_heads: list[int | None] | None = None) -> dict[str, Any]:
    total = len(samples)
    healthy = [s for s in samples if s.get("ok") is True]
    latencies = [float(s["latency_ms"]) for s in healthy]
    blocks = [int(s["head_block"]) for s in healthy]
    if reference_heads is None:
        head_lags = [0 for _ in healthy]
    else:
        head_lags = [
            max(0, reference_heads[index] - int(sample["head_block"]))
            for index, sample in enumerate(samples)
            if sample.get("ok") is True and index < len(reference_heads)
            and reference_heads[index] is not None
        ]
    head_lag = max(head_lags) if head_lags else (0 if healthy else None)
    success_rate = len(healthy) / total if total else 0.0
    p95 = percentile(latencies, 0.95)
    median = statistics.median(latencies) if latencies else None
    observation = None
    if healthy and p95 is not None and head_lag is not None:
        observation = score_route(RouteObservation(
            name=url,
            chain_id=42161,
            latency_ms=float(median),
            p95_latency_ms=float(p95),
            head_lag_blocks=head_lag,
            success_rate=success_rate,
            error_rate=1.0 - success_rate,
        ))
    return {
        "url": url,
        "samples": total,
        "healthy_samples": len(healthy),
        "success_rate": round(success_rate, 4),
        "median_latency_ms": round(float(median), 2) if median is not None else None,
        "p95_latency_ms": p95,
        "head_lag_blocks": head_lag,
        "eligible": bool(observation and observation.eligible),
        "score": observation.score if observation else None,
        "rejection_reasons": list(observation.reasons) if observation else ["no_healthy_samples"],
    }


def run_audit(urls: list[str], samples: int = 5, interval_seconds: float = 1.0) -> dict[str, Any]:
    if not urls or samples < 1 or interval_seconds < 0:
        raise ValueError("provide at least one URL, samples >= 1, and interval >= 0")
    collected: dict[str, list[dict[str, Any]]] = {url: [] for url in urls}
    for index in range(samples):
        for url in urls:
            collected[url].append(probe(url))
        if index + 1 < samples and interval_seconds:
            time.sleep(interval_seconds)
    reference_heads: list[int | None] = []
    for index in range(samples):
        round_heads = [
            int(collected[url][index]["head_block"])
            for url in urls if collected[url][index].get("ok") is True
        ]
        reference_heads.append(max(round_heads) if round_heads else None)
    summaries = [
        summarize_samples(url, data, reference_heads)
        for url, data in collected.items()
    ]
    ranked = sorted(
        (item for item in summaries if item["eligible"]),
        key=lambda item: (-float(item["score"]), item["p95_latency_ms"], item["url"]),
    )
    return {
        "service": "AEGIS HyperRoute route audit",
        "network": "Arbitrum One",
        "chain_id": 42161,
        "mode": "READ_ONLY_EVIDENCE_REPORT",
        "measured_at": datetime.now(timezone.utc).isoformat(),
        "sample_count_per_endpoint": samples,
        "ranking": [item["url"] for item in ranked],
        "endpoints": summaries,
        "limitations": [
            "Measurements describe only this sampling window and network location.",
            "RPC health does not prove transaction acceptance, ordering, inclusion, or finality.",
            "No signing, broadcasting, custody, fee collection, or automatic execution occurs.",
            "Only endpoints explicitly supplied to this tool are measured.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rpc", action="append", default=[], help="Read RPC URL; repeat to compare")
    parser.add_argument("--samples", type=int, default=5)
    parser.add_argument("--interval", type=float, default=1.0)
    parser.add_argument("--out", default="hyperroute-route-audit.json")
    args = parser.parse_args()
    env_urls = [u.strip() for u in os.getenv("AEGIS_ARBITRUM_RPCS", "").split(",") if u.strip()]
    urls = args.rpc or env_urls or [DEFAULT_RPC]
    report = run_audit(urls, args.samples, args.interval)
    Path(args.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["ranking"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
