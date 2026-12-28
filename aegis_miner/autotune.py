"""Bounded AEGIS hardware autotuner.

Runs finite local SHA-256d benchmark ranges and asks the operator for
per-configuration wall-power and temperature readings. It never connects to
a pool, submits shares, or runs continuously.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import subprocess
from pathlib import Path
from typing import Callable

from aegis_miner.ai_optimizer import (
    AdaptiveWorkerAdvisor,
    Measurement,
    WorkerConfig,
)

MAX_BENCHMARK_HASHES = 10_000_000
MAX_CANDIDATES = 24


def parse_worker_output(output: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in output.splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    required = {"hashes_checked", "elapsed_seconds", "hashrate_hps", "result"}
    if not required.issubset(values):
        raise ValueError("native worker output is incomplete")
    return values


def run_one(binary: Path, config: WorkerConfig, start: int, stop: int) -> dict:
    if not binary.is_file():
        raise FileNotFoundError(f"native worker not found: {binary}")
    if not (0 <= start < stop <= 2**32):
        raise ValueError("invalid nonce range")
    if stop - start > MAX_BENCHMARK_HASHES:
        raise ValueError(f"benchmark range is limited to {MAX_BENCHMARK_HASHES:,} hashes")

    # An all-zero target makes the range a throughput benchmark, not a
    # candidate-finding run. An accidental hit is treated as an invalid trial.
    header = "00" * 76
    target = "00" * 32
    completed = subprocess.run(
        [str(binary), header, target, str(start), str(stop),
         str(config.threads), str(config.chunk_size)],
        check=True, capture_output=True, text=True, timeout=900,
    )
    values = parse_worker_output(completed.stdout)
    if values["result"] != "RANGE_EXHAUSTED":
        raise RuntimeError("benchmark unexpectedly found a target; discard this trial")
    hashes = int(values["hashes_checked"])
    elapsed = float(values["elapsed_seconds"])
    rate = float(values["hashrate_hps"])
    if hashes != stop - start or elapsed <= 0 or not math.isfinite(rate) or rate <= 0:
        raise RuntimeError("benchmark returned incomplete or invalid measurements")
    return {
        "threads": config.threads,
        "chunk_size": config.chunk_size,
        "hashes_checked": hashes,
        "elapsed_seconds": elapsed,
        "hashrate_hps": rate,
    }


def run_autotune(
    binary: Path,
    thread_candidates: list[int],
    chunk_candidates: list[int],
    start: int,
    stop: int,
    measurement_reader: Callable[[WorkerConfig], tuple[float, float]],
) -> dict:
    configs = [
        WorkerConfig(threads=t, chunk_size=c)
        for t, c in itertools.product(thread_candidates, chunk_candidates)
    ]
    if not configs or len(configs) > MAX_CANDIDATES:
        raise ValueError(f"candidate matrix must contain 1..{MAX_CANDIDATES} configurations")
    cpu_limit = min(100, os.cpu_count() or 1)
    if any(c.threads > cpu_limit for c in configs):
        raise ValueError(f"thread candidates cannot exceed this host's CPU count ({cpu_limit})")
    if not (0 <= start < stop <= 2**32) or stop - start > MAX_BENCHMARK_HASHES:
        raise ValueError("use a positive finite range no larger than 10,000,000 hashes")

    advisor = AdaptiveWorkerAdvisor(configs)
    trials = []
    for config in configs:
        result = run_one(binary, config, start, stop)
        watts, temperature_c = measurement_reader(config)
        measurement = Measurement(
            hashrate_hps=result["hashrate_hps"],
            watts=watts,
            temperature_c=temperature_c,
        )
        reward = advisor.record(config, measurement)
        trials.append({**result, "measured_watts": watts,
                       "temperature_c": temperature_c, "ai_reward": round(reward, 8),
                       "safety_stop_recommended": advisor.safety_stop_recommended})
    report = advisor.report()
    return {
        "benchmark_type": "finite_local_sha256d_throughput_only",
        "range": {"start": start, "stop_exclusive": stop, "hashes_per_trial": stop - start},
        "trials": trials,
        "ai_advisor": report,
        "notice": (
            "No pool connection, share submission, wallet, payout, or profit claim. "
            "Results apply only to this host and this short benchmark window."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="AEGIS bounded AI hardware autotuner")
    parser.add_argument("--binary", default="./build/aegis_sha256d_worker")
    parser.add_argument("--threads", default="1,2")
    parser.add_argument("--chunks", default="4096,16384")
    parser.add_argument("--start", type=int, default=0)
    parser.add_argument("--stop", type=int, default=100000)
    parser.add_argument("--allow-local-cpu-benchmark", action="store_true")
    args = parser.parse_args()
    if not args.allow_local_cpu_benchmark:
        parser.error("refusing to run without --allow-local-cpu-benchmark")

    try:
        threads = [int(x) for x in args.threads.split(",")]
        chunks = [int(x) for x in args.chunks.split(",")]
        def read_measurements(config: WorkerConfig) -> tuple[float, float]:
            print(f"اندازه‌گیری برای threads={config.threads}, chunk={config.chunk_size}")
            watts = float(input("توان مصرفی کل سیستم به وات (از وات‌متر واقعی): ").strip())
            temperature = float(input("دمای CPU به سانتی‌گراد (از ابزار سخت‌افزار): ").strip())
            return watts, temperature

        result = run_autotune(Path(args.binary), threads, chunks, args.start,
                              args.stop, read_measurements)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError, subprocess.SubprocessError, RuntimeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
