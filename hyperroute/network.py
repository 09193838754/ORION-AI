"""Network topology and route policy for AEGIS HyperRoute.

This module is planning-only. It never signs or broadcasts transactions.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Iterable


@dataclass(frozen=True)
class Route:
    name: str
    url: str
    role: str
    supports_read: bool
    supports_submit: bool
    requires_raw_signed_tx: bool
    notes: str


ARBITRUM_ROUTES = (
    Route(
        name="Arbitrum Public RPC",
        url="https://arb1.arbitrum.io/rpc",
        role="general_rpc",
        supports_read=True,
        supports_submit=True,
        requires_raw_signed_tx=True,
        notes="Public endpoint; no uptime or latency SLA.",
    ),
    Route(
        name="Arbitrum Direct Sequencer",
        url="https://arb1-sequencer.arbitrum.io/rpc",
        role="submission_only",
        supports_read=False,
        supports_submit=True,
        requires_raw_signed_tx=True,
        notes="Submission-only endpoint; accepts eth_sendRawTransaction and eth_sendRawTransactionConditional.",
    ),
)


def plan_network(chain_id: int = 42161) -> dict:
    if chain_id != 42161:
        return {
            "status": "UNSUPPORTED_CHAIN",
            "chain_id": chain_id,
            "routes": [],
            "message": "MVP supports Arbitrum One only.",
        }
    return {
        "status": "PLANNING_ONLY",
        "network": "Arbitrum One",
        "chain_id": chain_id,
        "read_route": "Arbitrum Public RPC",
        "submission_candidates": [
            {
                **asdict(route),
                "availability": "CONFIGURED_NOT_LIVE_TESTED",
                "automatic_broadcast": False,
            }
            for route in ARBITRUM_ROUTES
            if route.supports_submit
        ],
        "safety": [
            "No private keys or seed phrases are accepted.",
            "No transaction is signed or broadcast by this planner.",
            "Every future broadcast requires explicit user approval.",
            "Direct Sequencer is not a general-purpose read RPC.",
        ],
    }


def rank_observed_routes(routes: Iterable[dict]) -> list[dict]:
    """Rank already-probed healthy read routes; never infer guarantees."""
    valid = [
        dict(route) for route in routes
        if route.get("ok") is True
        and route.get("chain_id") == 42161
        and isinstance(route.get("latency_ms"), (int, float))
        and isinstance(route.get("head_lag_blocks"), int)
    ]
    return sorted(
        valid,
        key=lambda route: (
            route["head_lag_blocks"],
            route["latency_ms"],
        ),
    )
