"""Bounded self-healing supervisor for an explicitly authorized AEGIS worker.

This module does not provision compute or bypass provider policies. It only
restarts a local worker command on a host where the operator has permission.
"""
from __future__ import annotations

from dataclasses import dataclass
import subprocess
import time
from typing import Callable, Sequence


@dataclass(frozen=True)
class SupervisorResult:
    exit_code: int
    attempts: int
    restarts: int
    exhausted: bool


def run_with_restarts(
    command: Sequence[str],
    *,
    max_restarts: int = 3,
    initial_backoff_seconds: float = 2.0,
    max_backoff_seconds: float = 30.0,
    run: Callable[..., int] | None = None,
    sleep: Callable[[float], None] = time.sleep,
    should_stop: Callable[[], bool] = lambda: False,
) -> SupervisorResult:
    """Run a worker and restart after failures with bounded exponential backoff.

    A zero exit is treated as an intentional clean stop. Non-zero exits and
    launch errors are retried up to max_restarts. The final error is surfaced;
    this supervisor never claims that a restart means mining is profitable.
    """
    if not command or any(not isinstance(part, str) or not part for part in command):
        raise ValueError("command must be a non-empty sequence of strings")
    if isinstance(max_restarts, bool) or max_restarts < 0:
        raise ValueError("max_restarts must be >= 0")
    if initial_backoff_seconds < 0 or max_backoff_seconds < 0:
        raise ValueError("backoff values must be >= 0")
    runner = run or subprocess.call
    attempts = 0
    restarts = 0
    delay = initial_backoff_seconds
    last_code = 0

    while True:
        if should_stop():
            return SupervisorResult(last_code, attempts, restarts, False)
        attempts += 1
        try:
            last_code = int(runner(list(command)))
        except OSError:
            last_code = 127
        if last_code == 0:
            return SupervisorResult(0, attempts, restarts, False)
        if restarts >= max_restarts:
            return SupervisorResult(last_code, attempts, restarts, True)
        if should_stop():
            return SupervisorResult(last_code, attempts, restarts, False)
        sleep(min(delay, max_backoff_seconds))
        restarts += 1
        delay = min(max(delay * 2, initial_backoff_seconds), max_backoff_seconds)
