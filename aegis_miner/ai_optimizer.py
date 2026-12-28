"""Lightweight online-learning controller for AEGIS worker tuning.

This module learns which CPU thread/chunk configurations perform best from
operator-provided measurements. It is advisory only: it never starts mining,
connects to a pool, or changes hardware settings.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable


@dataclass(frozen=True, order=True)
class WorkerConfig:
    threads: int
    chunk_size: int

    def __post_init__(self) -> None:
        if isinstance(self.threads, bool) or not 1 <= self.threads <= 256:
            raise ValueError("threads must be between 1 and 256")
        if isinstance(self.chunk_size, bool) or not 1 <= self.chunk_size <= (1 << 32):
            raise ValueError("chunk_size must be between 1 and 2**32")


@dataclass(frozen=True)
class Measurement:
    hashrate_hps: float
    watts: float
    temperature_c: float
    rejected_share_ratio: float = 0.0

    def __post_init__(self) -> None:
        values = (self.hashrate_hps, self.watts, self.temperature_c, self.rejected_share_ratio)
        if any(not math.isfinite(v) for v in values):
            raise ValueError("measurement values must be finite")
        if self.hashrate_hps < 0 or self.watts <= 0:
            raise ValueError("hashrate must be non-negative and watts must be positive")
        if not 0 <= self.rejected_share_ratio <= 1:
            raise ValueError("rejected_share_ratio must be in [0, 1]")


@dataclass
class _Arm:
    trials: int = 0
    reward_sum: float = 0.0

    @property
    def mean_reward(self) -> float:
        return self.reward_sum / self.trials if self.trials else 0.0


class AdaptiveWorkerAdvisor:
    """UCB1 online learner; learns efficiency, not cryptographic outcomes."""

    def __init__(
        self,
        candidates: Iterable[WorkerConfig],
        *,
        soft_temperature_c: float = 75.0,
        hard_temperature_c: float = 85.0,
        max_rejected_ratio: float = 0.02,
        exploration: float = 1.41421356237,
    ) -> None:
        unique = tuple(dict.fromkeys(candidates))
        if not unique:
            raise ValueError("at least one candidate configuration is required")
        if not (0 < soft_temperature_c < hard_temperature_c):
            raise ValueError("temperature limits must satisfy 0 < soft < hard")
        if not 0 <= max_rejected_ratio <= 1 or exploration < 0:
            raise ValueError("invalid rejection limit or exploration coefficient")
        self._arms = {config: _Arm() for config in unique}
        self.soft_temperature_c = soft_temperature_c
        self.hard_temperature_c = hard_temperature_c
        self.max_rejected_ratio = max_rejected_ratio
        self.exploration = exploration
        self.safety_stop_recommended = False

    @property
    def total_trials(self) -> int:
        return sum(arm.trials for arm in self._arms.values())

    def recommend(self) -> WorkerConfig:
        """Return the next configuration to benchmark, not an auto-run command."""
        for config, arm in self._arms.items():
            if arm.trials == 0:
                return config
        total = max(1, self.total_trials)
        return max(
            self._arms,
            key=lambda config: (
                self._arms[config].mean_reward
                + self.exploration * math.sqrt(math.log(total) / self._arms[config].trials)
            ),
        )

    def record(self, config: WorkerConfig, measurement: Measurement) -> float:
        if config not in self._arms:
            raise ValueError("configuration was not in the candidate set")

        unsafe = (
            measurement.temperature_c >= self.hard_temperature_c
            or measurement.rejected_share_ratio > self.max_rejected_ratio
        )
        self.safety_stop_recommended = unsafe
        if unsafe:
            reward = 0.0
        else:
            efficiency = measurement.hashrate_hps / measurement.watts
            reward = math.log1p(efficiency)
            if measurement.temperature_c > self.soft_temperature_c:
                span = self.hard_temperature_c - self.soft_temperature_c
                reward *= max(0.0, (self.hard_temperature_c - measurement.temperature_c) / span)
        arm = self._arms[config]
        arm.trials += 1
        arm.reward_sum += reward
        return reward

    def report(self) -> dict:
        ranked = sorted(
            self._arms.items(),
            key=lambda item: (item[1].mean_reward, item[1].trials),
            reverse=True,
        )
        best = ranked[0]
        return {
            "total_trials": self.total_trials,
            "recommended_config": {
                "threads": best[0].threads,
                "chunk_size": best[0].chunk_size,
            },
            "safety_stop_recommended": self.safety_stop_recommended,
            "ranking": [
                {
                    "threads": config.threads,
                    "chunk_size": config.chunk_size,
                    "trials": arm.trials,
                    "mean_reward": round(arm.mean_reward, 8),
                }
                for config, arm in ranked
            ],
            "notice": "advisory benchmark learning only; no worker is started or controlled",
        }


def estimate_net_profit_per_day(
    *,
    observed_revenue_per_day: float,
    average_watts: float,
    electricity_price_per_kwh: float,
) -> dict:
    """Calculate net from externally verified revenue and measured power inputs."""
    values = (observed_revenue_per_day, average_watts, electricity_price_per_kwh)
    if any(not math.isfinite(v) for v in values):
        raise ValueError("economic inputs must be finite")
    if observed_revenue_per_day < 0 or average_watts < 0 or electricity_price_per_kwh < 0:
        raise ValueError("economic inputs must be non-negative")
    energy_kwh_day = average_watts * 24.0 / 1000.0
    electricity_cost_day = energy_kwh_day * electricity_price_per_kwh
    return {
        "energy_kwh_per_day": round(energy_kwh_day, 6),
        "electricity_cost_per_day": round(electricity_cost_day, 6),
        "observed_revenue_per_day": round(observed_revenue_per_day, 6),
        "net_before_other_costs_per_day": round(observed_revenue_per_day - electricity_cost_day, 6),
        "notice": "revenue must come from verified pool/accounting records; this is not a forecast",
    }
