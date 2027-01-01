"""AEGIS Company OS v1: deterministic deal and action guardrails.

This module is a policy core, not an autonomous legal agent, CRM database,
payment processor, wallet, signer, or contract execution service.
"""
from __future__ import annotations

from typing import Any

PRODUCT_PAYMENT_ASSET = "USDC"
SUPPORTED_NETWORKS = {"42161": "Arbitrum One"}

LEAD_STATES = (
    "DISCOVERED", "QUALIFIED", "DRAFT_READY", "APPROVED_TO_CONTACT",
    "CONTACTED", "REPLIED", "PILOT_SCOPED", "CONTRACT_DRAFTED",
    "CONTRACT_APPROVED", "SIGNED", "WON", "LOST",
)
LEAD_TRANSITIONS = {
    "DISCOVERED": {"QUALIFIED", "LOST"},
    "QUALIFIED": {"DRAFT_READY", "LOST"},
    "DRAFT_READY": {"APPROVED_TO_CONTACT", "LOST"},
    "APPROVED_TO_CONTACT": {"CONTACTED", "LOST"},
    "CONTACTED": {"REPLIED", "LOST"},
    "REPLIED": {"PILOT_SCOPED", "LOST"},
    "PILOT_SCOPED": {"CONTRACT_DRAFTED", "LOST"},
    "CONTRACT_DRAFTED": {"CONTRACT_APPROVED", "PILOT_SCOPED", "LOST"},
    "CONTRACT_APPROVED": {"SIGNED", "CONTRACT_DRAFTED", "LOST"},
    "SIGNED": {"WON", "LOST"},
    "WON": set(),
    "LOST": set(),
}

SENSITIVE_ACTIONS = {
    "send_outreach", "send_quote", "send_contract", "sign_contract",
    "issue_invoice", "publish_report", "move_funds", "change_production",
}
REQUIRED_DEAL_FIELDS = (
    "counterparty_name", "source_url", "scope", "jurisdiction",
    "payment_method", "payment_asset", "payment_network",
)
REQUIRED_REVIEWS = (
    "jurisdiction_review", "sanctions_review", "counterparty_review",
    "tax_review", "data_consent",
)


def transition_lead(current: str, target: str) -> dict[str, Any]:
    """Validate a CRM transition; never sends a message or creates a contract."""
    if current not in LEAD_TRANSITIONS or target not in LEAD_STATES:
        return {"ok": False, "status": "INVALID_STATE", "current": current, "target": target}
    if target not in LEAD_TRANSITIONS[current]:
        return {"ok": False, "status": "TRANSITION_NOT_ALLOWED", "current": current, "target": target}
    return {"ok": True, "status": "TRANSITION_VALID", "current": current, "target": target}


def evaluate_deal(deal: dict[str, Any]) -> dict[str, Any]:
    """Return HOLD/BLOCK or readiness for human review under AEGIS policy.

    All compliance checks are evidence inputs supplied by a qualified reviewer.
    This function does not perform sanctions screening or give legal/tax advice.
    """
    if not isinstance(deal, dict):
        raise TypeError("deal must be a dictionary")

    reasons: list[str] = []
    missing = [key for key in REQUIRED_DEAL_FIELDS if not str(deal.get(key, "")).strip()]
    if missing:
        reasons.extend("missing required field: " + key for key in missing)

    method = str(deal.get("payment_method", "")).strip().upper()
    asset = str(deal.get("payment_asset", "")).strip().upper()
    network = str(deal.get("payment_network", "")).strip()

    blocked = False
    if method and method != "CRYPTO":
        blocked = True
        reasons.append("bank/fiat payment is not accepted by product policy")
    if asset and asset != PRODUCT_PAYMENT_ASSET:
        blocked = True
        reasons.append("only USDC is supported by the initial pilot policy")
    if network and network not in SUPPORTED_NETWORKS:
        blocked = True
        reasons.append("payment network is not in the approved initial network allowlist")

    forbidden_capabilities = (
        "wallet_custody", "private_key_access", "signing", "transaction_submission",
    )
    for capability in forbidden_capabilities:
        if deal.get(capability) is True:
            blocked = True
            reasons.append("forbidden capability requested: " + capability)

    review_values = {}
    for key in REQUIRED_REVIEWS:
        value = str(deal.get(key, "PENDING")).strip().upper()
        review_values[key] = value
        if value == "FAIL":
            blocked = True
            reasons.append("review failed: " + key)
        elif value != "PASS":
            reasons.append("review incomplete: " + key)

    kyc = str(deal.get("kyc_review", "PENDING")).strip().upper()
    if kyc not in {"PASS", "NOT_REQUIRED"}:
        reasons.append("KYC review incomplete: kyc_review")

    if blocked:
        decision = "BLOCK"
    elif missing or any(review_values[k] != "PASS" for k in REQUIRED_REVIEWS) or kyc not in {"PASS", "NOT_REQUIRED"}:
        decision = "HOLD"
    else:
        decision = "READY_FOR_HUMAN_REVIEW"
        reasons.append("all supplied policy checks passed; this is not contract acceptance")

    return {
        "product": "AEGIS Company OS",
        "policy_version": "company-os-deal-gate-v1",
        "decision": decision,
        "reasons": reasons,
        "payment_policy": {
            "method": "CRYPTO_ONLY",
            "asset": PRODUCT_PAYMENT_ASSET,
            "network_allowlist": SUPPORTED_NETWORKS,
        },
        "review_inputs": review_values,
        "kyc_review": kyc,
        "contract_accepted": False,
        "signature_authorized": False,
        "payment_requested": False,
        "funds_moved": False,
        "human_approval_required": True,
        "limitations": [
            "Compliance review fields must be verified by qualified humans; this module does not screen counterparties.",
            "Crypto-only is a product preference, not an exemption from sanctions, KYC, tax, consumer, or contract law.",
            "READY_FOR_HUMAN_REVIEW is not legal approval, offer acceptance, signature, invoice, or payment confirmation.",
            "No email, message, contract, invoice, wallet, or transaction action is performed.",
        ],
    }


def gate_external_action(action: str, approval: dict[str, Any] | None = None, *, recipient: str | None = None, content_sha256: str | None = None) -> dict[str, Any]:
    """Require exact owner approval for any external/high-impact action.

    A passing gate only marks an action ready for a human operator. It never
    executes the action.
    """
    if action not in SENSITIVE_ACTIONS:
        return {"decision": "BLOCK", "reason": "unknown or unsupported action"}
    if not isinstance(approval, dict):
        return {"decision": "HOLD", "reason": "explicit owner approval is required"}
    if not recipient or not content_sha256:
        return {"decision": "HOLD", "reason": "the exact recipient and content fingerprint must be supplied"}
    required = ("approved", "approver", "action", "content_sha256", "recipient")
    if any(not approval.get(key) for key in required):
        return {"decision": "HOLD", "reason": "approval record is incomplete"}
    if approval.get("approved") is not True or approval.get("approver") != "owner":
        return {"decision": "BLOCK", "reason": "approval must be explicit and come from the owner"}
    if approval.get("action") != action:
        return {"decision": "BLOCK", "reason": "approval action does not match requested action"}
    if approval.get("recipient") != recipient:
        return {"decision": "BLOCK", "reason": "approval recipient does not match requested recipient"}
    digest = str(approval.get("content_sha256", ""))
    expected_digest = str(content_sha256)
    if len(digest) != 64 or any(c not in "0123456789abcdefABCDEF" for c in digest):
        return {"decision": "BLOCK", "reason": "approval must bind to a SHA-256 content fingerprint"}
    if digest.lower() != expected_digest.lower():
        return {"decision": "BLOCK", "reason": "approval content fingerprint does not match the exact content to be acted on"}
    return {
        "decision": "READY_FOR_MANUAL_EXECUTION",
        "reason": "exact action, recipient, and content fingerprint have owner approval",
        "executed": False,
        "human_operator_must_execute": True,
    }


def revenue_status(contract_status: str, payment_evidence_status: str) -> str:
    """Keep pipeline value separate from received revenue."""
    if payment_evidence_status == "USER_CONFIRMED_RECEIVED" and contract_status == "SIGNED":
        return "RECEIVED"
    if contract_status == "SIGNED":
        return "CONTRACTED_NOT_RECEIVED"
    if contract_status in {"PROPOSED", "DRAFTED", "APPROVED"}:
        return "PROPOSED"
    return "NONE"
