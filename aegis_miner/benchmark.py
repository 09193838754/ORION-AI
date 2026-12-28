"""Bounded native SHA-256d calibration for AEGIS.

Benchmarks only operator-authorized local CPU capacity over a finite nonce
range. It never contacts a pool or submits shares.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import time
from pathlib import Path


def parse_worker_output(output: str) -> dict[str, str]:
    result: dict[str, str] = {}
    for line in output.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            result[key.strip()] = value.strip()
    required = {"hashes_checked", "elapsed_seconds", "hashrate_hps", "result"}
    missing = required - result.keys()
    if missing:
        raise ValueError(f"native worker output missing: {', '.join(sorted(missing))}")
    return result


def benchmark(binary: Path, header: str, target: str, nonce_count: int,
              thread_candidates: list[int], chunk_candidates: list[int]) -> dict:
    if nonce_count < 1 or nonce_count > 5_000_000:
        raise ValueError("nonce_count must be between 1 and 5,000,000")
    cpu_count = os.cpu_count() or 1
    if not binary.is_file():
        raise FileNotFoundError(f"native worker not found: {binary}")
    if len(header) != 152 or any(c not in "0123456789abcdefABCDEF" for c in header):
        raise ValueError("header must be 76 bytes encoded as 152 hex characters")
    if len(target) != 64 or any(c not in "0123456789abcdefABCDEF" for c in target):
        raise ValueError("target must be 32 bytes encoded as 64 hex characters")

    rows = []
    for threads in sorted(set(thread_candidates)):
        if not 1 <= threads <= min(cpu_count, 8):
            raise ValueError(f"threads must be in [1, {min(cpu_count, 8)}] on this host")
        for chunk in sorted(set(chunk_candidates)):
            if not 1 <= chunk <= nonce_count:
                raise ValueError("chunk sizes must be within [1, nonce_count]")
            command = [str(binary), header, target, "0", str(nonce_count),
                       str(threads), str(chunk)]
            started = time.perf_counter()
            completed = subprocess.run(command, check=True, capture_output=True,
                                       text=True, timeout=180)
            wall_seconds = time.perf_counter() - started
            parsed = parse_worker_output(completed.stdout)
            hashes = int(parsed["hashes_checked"])
            elapsed = float(parsed["elapsed_seconds"])
            if hashes <= 0 or elapsed <= 0:
                raise ValueError("worker returned a non-positive measurement")
            rows.append({
                "threads": threads,
                "chunk_size": chunk,
                "hashes_checked": hashes,
                "worker_seconds": elapsed,
                "wall_seconds": wall_seconds,
                "hashrate_hps": float(parsed["hashrate_hps"]),
                "result": parsed["result"],
            })

    ranked = sorted(rows, key=lambda row: row["hashrate_hps"], reverse=True)
    best = ranked[0]
    return {
        "schema": "aegis.native-calibration.v1",
        "host_logical_cpus": cpu_count,
        "nonce_count_per_trial": nonce_count,
        "trials": rows,
        "recommended_config": {
            "threads": best["threads"],
            "chunk_size": best["chunk_size"],
            "measured_hashrate_hps": best["hashrate_hps"],
        },
        "median_hashrate_hps": statistics.median(r["hashrate_hps"] for r in rows),
        "notice": (
            "Finite local benchmark only. No pool connection, valid share submission, "
            "wallet, payout, sustained thermal test, power measurement, or profitability proof."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="AEGIS bounded native CPU calibration")
    parser.add_argument("--binary", default="./build/aegis_sha256d_worker")
    parser.add_argument("--nonce-count", type=int, default=250_000)
    parser.add_argument("--threads", default="1,2,4",
                        help="comma-separated real worker counts; each is capped by host CPUs and 8")
    parser.add_argument("--chunks", default="4096,65536",
                        help="comma-separated chunk sizes")
    parser.add_argument("--output", default="aegis-calibration.json")
    parser.add_argument("--allow-local-cpu-scan", action="store_true",
                        help="acknowledge finite use of authorized local CPU resources")
    args = parser.parse_args()
    if not args.allow_local_cpu_scan:
        parser.error("refusing to run without --allow-local-cpu-scan")
    threads = [int(value) for value in args.threads.split(",")]
    chunks = [int(value) for value in args.chunks.split(",")]
    result = benchmark(Path(args.binary), "00" * 76, "00" * 32,
                       args.nonce_count, threads, chunks)
    Path(args.output).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
