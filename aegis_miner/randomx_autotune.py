"""RandomX-aware bounded AI autotuning for AEGIS.

Runs finite local RandomX throughput trials and ranks CPU configurations using
operator-measured wall power and temperature. It does not connect to a pool.
"""
from __future__ import annotations

import itertools
import math
import os
import subprocess
from pathlib import Path
from typing import Callable

from aegis_miner.ai_optimizer import AdaptiveWorkerAdvisor, Measurement, WorkerConfig
from aegis_miner.autotune import MAX_BENCHMARK_HASHES, MAX_CANDIDATES, parse_worker_output


def run_randomx_trial(
    binary: Path, config: WorkerConfig, *, blob_hex: str, seed_key_hex: str,
    nonce_offset: int, start: int, stop: int,
) -> dict:
    """Benchmark a finite RandomX nonce interval with an impossible zero target."""
    if not binary.is_file():
        raise FileNotFoundError(f"RandomX worker not found: {binary}")
    if not (0 <= start < stop <= 2**32) or stop - start > MAX_BENCHMARK_HASHES:
        raise ValueError(f"nonce interval must contain 1..{MAX_BENCHMARK_HASHES:,} hashes")
    if not blob_hex or len(blob_hex) % 2 or any(c not in "0123456789abcdefABCDEF" for c in blob_hex):
        raise ValueError("blob_hex must be non-empty even-length hexadecimal")
    if len(blob_hex) // 2 > 4096 or len(blob_hex) // 2 < 4:
        raise ValueError("blob must be 4..4096 bytes")
    if not seed_key_hex or len(seed_key_hex) % 2 or any(c not in "0123456789abcdefABCDEF" for c in seed_key_hex):
        raise ValueError("seed_key_hex must be non-empty even-length hexadecimal")
    if len(seed_key_hex) // 2 > 60:
        raise ValueError("RandomX seed key must be at most 60 bytes")
    if isinstance(nonce_offset, bool) or not 0 <= nonce_offset <= len(blob_hex) // 2 - 4:
        raise ValueError("nonce_offset must identify a 4-byte field inside the blob")
    if config.threads > min(100, os.cpu_count() or 1):
        raise ValueError("thread count exceeds this host's CPU limit")

    # A zero target means this is a throughput-only benchmark, not a mining job.
    cmd = [
        str(binary), blob_hex, seed_key_hex, str(nonce_offset), "00" * 32,
        str(start), str(stop), str(config.threads), str(config.chunk_size),
    ]
    completed = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=1800)
    values = parse_worker_output(completed.stdout)
    if values.get("algorithm") != "RandomX":
        raise RuntimeError("worker did not identify itself as RandomX")
    if values["result"] != "RANGE_EXHAUSTED":
        raise RuntimeError("benchmark unexpectedly found a target; discard this trial")
    hashes = int(values["hashes_checked"])
    elapsed = float(values["elapsed_seconds"])
    rate = float(values["hashrate_hps"])
    if hashes != stop - start or elapsed <= 0 or not math.isfinite(rate) or rate <= 0:
        raise RuntimeError("RandomX worker returned incomplete or invalid measurements")
    return {
        "algorithm": "RandomX", "threads": config.threads,
        "chunk_size": config.chunk_size, "hashes_checked": hashes,
        "elapsed_seconds": elapsed, "hashrate_hps": rate,
    }


def run_randomx_autotune(
    binary: Path, thread_candidates: list[int], chunk_candidates: list[int], *,
    blob_hex: str, seed_key_hex: str, nonce_offset: int, start: int, stop: int,
    measurement_reader: Callable[[WorkerConfig], tuple[float, float]],
) -> dict:
    configs = [
        WorkerConfig(threads=t, chunk_size=c)
        for t, c in itertools.product(thread_candidates, chunk_candidates)
    ]
    if not configs or len(configs) > MAX_CANDIDATES:
        raise ValueError(f"candidate matrix must contain 1..{MAX_CANDIDATES} configurations")
    advisor = AdaptiveWorkerAdvisor(configs)
    trials = []
    for config in configs:
        result = run_randomx_trial(
            binary, config, blob_hex=blob_hex, seed_key_hex=seed_key_hex,
            nonce_offset=nonce_offset, start=start, stop=stop,
        )
        watts, temperature_c = measurement_reader(config)
        measurement = Measurement(
            hashrate_hps=result["hashrate_hps"], watts=watts,
            temperature_c=temperature_c,
        )
        reward = advisor.record(config, measurement)
        trials.append({
            **result, "measured_watts": watts, "temperature_c": temperature_c,
            "ai_reward": round(reward, 8),
            "safety_stop_recommended": advisor.safety_stop_recommended,
        })
        if advisor.safety_stop_recommended:
            break
    return {
        "algorithm": "RandomX",
        "benchmark_type": "finite_local_randomx_throughput_only",
        "range": {"start": start, "stop_exclusive": stop, "hashes_per_trial": stop - start},
        "trials": trials, "ai_advisor": advisor.report(),
        "notice": (
            "No valid network job, pool connection, share submission, wallet, payout, "
            "or profit claim. Use a current network job only in a separately validated "
            "miner; this benchmark uses synthetic input and a zero target."
        ),
    }
