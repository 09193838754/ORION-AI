"""Deterministic adaptive routing and outcome-based fee policy.

Decision-only MVP: this module does not sign, broadcast, custody, or collect funds.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class RouteObservation:
    name: str
    chain_id: int
    latency_ms: float
    p95_latency_ms: float
    head_lag_blocks: int
    success_rate: float
    error_rate: float
    estimated_cost_usd: float = 0.0
    privacy_score: float = 0.5
    enabled: bool = True


@dataclass(frozen=True)
class RouteDecision:
    name: str
    score: float
    eligible: bool
    reasons: tuple[str, ...]


def score_route(obs: RouteObservation, *, max_head_lag: int = 2,
                max_p95_ms: float = 2500.0) -> RouteDecision:
    reasons: list[str] = []
    if not obs.enabled:
        reasons.append("disabled")
    if obs.chain_id != 42161:
        reasons.append("wrong_chain")
    if obs.head_lag_blocks < 0 or obs.head_lag_blocks > max_head_lag:
        reasons.append("stale_head")
    if obs.latency_ms < 0 or obs.p95_latency_ms <= 0 or obs.p95_latency_ms > max_p95_ms:
        reasons.append("latency_out_of_policy")
    if not 0 <= obs.success_rate <= 1 or obs.success_rate < 0.98:
        reasons.append("success_rate_below_98pct")
    if not 0 <= obs.error_rate <= 1 or obs.error_rate > 0.02:
        reasons.append("error_rate_above_2pct")
    if obs.estimated_cost_usd < 0 or not 0 <= obs.privacy_score <= 1:
        reasons.append("invalid_cost_or_privacy_metric")
    if reasons:
        return RouteDecision(obs.name, 0.0, False, tuple(reasons))

    # Lower is better for latency/cost; higher is better for reliability/privacy.
    latency = max(0.0, 1.0 - obs.p95_latency_ms / max_p95_ms)
    freshness = 1.0 - obs.head_lag_blocks / (max_head_lag + 1)
    cost = 1.0 / (1.0 + obs.estimated_cost_usd)
    score = (
        0.30 * obs.success_rate
        + 0.25 * latency
        + 0.20 * freshness
        + 0.15 * cost
        + 0.10 * obs.privacy_score
    )
    return RouteDecision(obs.name, round(score, 6), True, ())


def rank_routes(observations: Iterable[RouteObservation]) -> list[RouteDecision]:
    decisions = [score_route(o) for o in observations]
    return sorted(
        (d for d in decisions if d.eligible),
        key=lambda d: (-d.score, d.name),
    )


def quote_service_fee_usd(transaction_value_usd: float, *, bps: int = 5,
                           min_fee_usd: float = 0.01,
                           max_fee_usd: float = 2.00) -> float:
    """Transparent indicative service fee; 5 bps default, never charged here."""
    if transaction_value_usd < 0 or bps < 0 or min_fee_usd < 0 or max_fee_usd < min_fee_usd:
        raise ValueError("invalid fee parameters")
    if transaction_value_usd == 0 or bps == 0:
        return 0.0
    raw = transaction_value_usd * bps / 10_000
    return round(min(max(raw, min_fee_usd), max_fee_usd), 6)


def fee_collection_eligibility(*, receipt_status: str, user_opt_in: bool,
                               fee_quote_usd: float, destination_verified: bool) -> dict:
    """Gate for a future fee adapter; eligibility is not a payment action."""
    eligible = (
        receipt_status == "success"
        and user_opt_in is True
        and destination_verified is True
        and fee_quote_usd > 0
    )
    return {
        "eligible": eligible,
        "action": "REQUIRES_SEPARATE_APPROVED_PAYMENT_ADAPTER" if eligible else "NO_CHARGE",
        "reason": "success_opted_in_verified" if eligible else "success_consent_or_verification_missing",
    }
