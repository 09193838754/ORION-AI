"""Run bounded local native workers through the AEGIS lease coordinator.

This is an operator-invoked finite-range scanner, not a daemon or pool miner.
It requires explicit acknowledgement and never starts on import.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import subprocess
import threading
from pathlib import Path

from aegis_miner.virtual_cluster import Virtual100CoreCoordinator


def parse_output(output: str) -> dict:
    values = {}
    for line in output.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    if "hashes_checked" not in values or "result" not in values:
        raise RuntimeError("native worker returned incomplete output")
    return values


def run_cluster(binary: Path, header: str, target: str, start: int, stop: int,
                workers: int, chunk_size: int) -> dict:
    if not binary.is_file():
        raise FileNotFoundError(f"native worker not found: {binary}")
    if not re.fullmatch(r"[0-9a-fA-F]{152}", header):
        raise ValueError("header must be exactly 76 bytes (152 hex chars)")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", target):
        raise ValueError("target must be exactly 32 bytes (64 hex chars)")
    cpu_limit = os.cpu_count() or 1
    if not (1 <= workers <= min(100, cpu_limit)):
        raise ValueError(f"workers must be between 1 and {min(100, cpu_limit)} on this host")
    coordinator = Virtual100CoreCoordinator(
        nonce_start=start, nonce_stop=stop, chunk_size=chunk_size,
        virtual_slots=100, available_workers=workers,
    )
    stop_event = threading.Event()
    results = []
    results_lock = threading.Lock()

    def worker_loop(worker_id: str):
        while not stop_event.is_set():
            lease = coordinator.lease(worker_id)
            if lease is None:
                return
            cmd = [str(binary), header, target, str(lease.start),
                   str(lease.stop), "1", str(chunk_size)]
            try:
                completed = subprocess.run(
                    cmd, check=True, capture_output=True, text=True, timeout=3600
                )
                result = parse_output(completed.stdout)
                found_nonce = int(result["nonce"]) if result["result"] == "FOUND" else None
                coordinator.complete(worker_id, lease.lease_id,
                                     int(result["hashes_checked"]), found_nonce)
                with results_lock:
                    results.append({"worker": worker_id, "lease": lease.lease_id,
                                    "start": lease.start, "stop": lease.stop,
                                    **result})
                if found_nonce is not None:
                    stop_event.set()
                    return
            except Exception:
                # subprocess.run has reaped/killed a timed-out child before this
                # lease is reclaimed. Other active workers remain independent.
                coordinator.reclaim(worker_id, lease.lease_id)
                raise

    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(worker_loop, f"cpu-{i:02d}") for i in range(workers)]
        for future in concurrent.futures.as_completed(futures):
            try:
                future.result()
            except Exception as exc:
                stop_event.set()
                errors.append(str(exc))
    if errors:
        raise RuntimeError("; ".join(errors))
    return {"scheduler": coordinator.status, "worker_results": results,
            "notice": "finite local scan only; no pool, share submission, wallet or payout"}


def main():
    parser = argparse.ArgumentParser(description="AEGIS bounded native worker orchestrator")
    parser.add_argument("--binary", default="./build/aegis_sha256d_worker")
    parser.add_argument("--header", required=True, help="76-byte header prefix in hex")
    parser.add_argument("--target", required=True, help="256-bit target in big-endian hex")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int, required=True, help="exclusive nonce end, <= 2**32")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--chunk-size", type=int, default=100000)
    parser.add_argument("--allow-local-cpu-scan", action="store_true",
                        help="explicitly acknowledge use of authorized local CPU resources")
    args = parser.parse_args()
    if not args.allow_local_cpu_scan:
        parser.error("refusing to run without --allow-local-cpu-scan")
    if not (0 <= args.start < args.stop <= 2**32):
        parser.error("require 0 <= start < stop <= 2**32")
    if args.chunk_size <= 0:
        parser.error("--chunk-size must be positive")
    result = run_cluster(Path(args.binary), args.header, args.target,
                         args.start, args.stop, args.workers, args.chunk_size)
    for item in result["worker_results"]:
        print("WORKER " + " ".join(f"{k}={v}" for k, v in item.items()))
    print("SCHEDULER " + " ".join(f"{k}={v}" for k, v in result["scheduler"].items()))
    print("NOTICE " + result["notice"])


if __name__ == "__main__":
    main()
