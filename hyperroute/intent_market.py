"""Intent-to-Evidence market: deterministic, non-custodial provider selection."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable

@dataclass(frozen=True)
class RoutingIntent:
    intent_id: str
    chain_id: int
    required_capabilities: tuple[str, ...]
    max_total_fee_usd: float
    max_p95_latency_ms: float = 2500.0
    min_success_rate: float = 0.99
    min_privacy_score: float = 0.5

@dataclass(frozen=True)
class ProviderOffer:
    provider_id: str
    chain_id: int
    capabilities: tuple[str, ...]
    service_fee_usd: float
    estimated_network_cost_usd: float
    p95_latency_ms: float
    success_rate: float
    privacy_score: float
    quote_expires_at: int
    evidence_ref: str
    enabled: bool = True

@dataclass(frozen=True)
class OfferDecision:
    provider_id: str
    eligible: bool
    score: float
    total_cost_usd: float
    reasons: tuple[str, ...]

def evaluate_offer(intent: RoutingIntent, offer: ProviderOffer, *, now_unix: int) -> OfferDecision:
    reasons: list[str] = []
    if not intent.intent_id.strip(): reasons.append("missing_intent_id")
    if not offer.provider_id.strip(): reasons.append("missing_provider_id")
    if not offer.enabled: reasons.append("provider_disabled")
    if offer.chain_id != intent.chain_id: reasons.append("wrong_chain")
    missing = set(intent.required_capabilities) - set(offer.capabilities)
    if missing: reasons.append("missing_capabilities:" + ",".join(sorted(missing)))
    if offer.quote_expires_at <= now_unix: reasons.append("quote_expired")
    if not offer.evidence_ref.strip(): reasons.append("missing_evidence_reference")
    if offer.service_fee_usd < 0 or offer.estimated_network_cost_usd < 0: reasons.append("negative_cost")
    if offer.p95_latency_ms <= 0 or offer.p95_latency_ms > intent.max_p95_latency_ms:
        reasons.append("latency_out_of_policy")
    if not 0 <= offer.success_rate <= 1 or offer.success_rate < intent.min_success_rate:
        reasons.append("reliability_below_policy")
    if not 0 <= offer.privacy_score <= 1 or offer.privacy_score < intent.min_privacy_score:
        reasons.append("privacy_below_policy")
    total = offer.service_fee_usd + offer.estimated_network_cost_usd
    if total > intent.max_total_fee_usd: reasons.append("total_cost_over_budget")
    if reasons:
        return OfferDecision(offer.provider_id, False, 0.0, round(total, 6), tuple(reasons))
    latency_quality = 1.0 - offer.p95_latency_ms / intent.max_p95_latency_ms
    budget_efficiency = 1.0 - total / max(intent.max_total_fee_usd, 0.000001)
    score = (0.35 * offer.success_rate + 0.25 * latency_quality
             + 0.20 * offer.privacy_score + 0.20 * budget_efficiency)
    return OfferDecision(offer.provider_id, True, round(score, 6), round(total, 6), ())

def rank_offers(intent: RoutingIntent, offers: Iterable[ProviderOffer], *, now_unix: int) -> list[OfferDecision]:
    decisions = [evaluate_offer(intent, offer, now_unix=now_unix) for offer in offers]
    return sorted((d for d in decisions if d.eligible),
                  key=lambda d: (-d.score, d.total_cost_usd, d.provider_id))

def public_decision_record(intent: RoutingIntent, decision: OfferDecision) -> dict:
    return {
        "intent_id": intent.intent_id,
        "chain_id": intent.chain_id,
        "selected_provider": decision.provider_id if decision.eligible else None,
        "eligible": decision.eligible,
        "score": decision.score,
        "total_cost_usd": decision.total_cost_usd,
        "reasons": list(decision.reasons),
        "decision_model": "AEGIS_INTENT_MARKET_V1",
        "record_type": "AUDITABLE_DECISION_NOT_SIGNED_ATTESTATION",
    }
