"""Prepaid service-fee authorization gate.
Policy only: no invoice, custody, chain query, signing, broadcast, or transfer.
A trusted payment verifier must supply a verified PaymentProof.
"""
from __future__ import annotations
from dataclasses import dataclass
from enum import Enum

class IntentStatus(str, Enum):
    AWAITING_PAYMENT = "awaiting_payment"
    PAID = "paid"
    AUTHORIZED = "authorized"
    EXPIRED = "expired"
    REJECTED = "rejected"

@dataclass(frozen=True)
class FeeIntent:
    intent_id: str
    chain_id: int
    asset: str
    treasury_address: str
    amount_atomic: int
    expires_at_unix: int

@dataclass(frozen=True)
class PaymentProof:
    tx_hash: str
    chain_id: int
    asset: str
    recipient: str
    amount_atomic: int
    confirmations: int
    receipt_success: bool
    verifier_trusted: bool
    intent_id: str

@dataclass(frozen=True)
class Authorization:
    status: IntentStatus
    can_submit: bool
    reason: str

def verify_prepaid_fee(intent: FeeIntent, proof: PaymentProof | None, *,
                       now_unix: int, minimum_confirmations: int = 2) -> Authorization:
    if not intent.intent_id or not intent.treasury_address or not intent.asset:
        return Authorization(IntentStatus.REJECTED, False, "invalid_intent")
    if intent.amount_atomic <= 0 or intent.chain_id <= 0:
        return Authorization(IntentStatus.REJECTED, False, "invalid_fee_amount_or_chain")
    if now_unix > intent.expires_at_unix:
        return Authorization(IntentStatus.EXPIRED, False, "intent_expired")
    if proof is None:
        return Authorization(IntentStatus.AWAITING_PAYMENT, False, "payment_not_verified")
    if not proof.verifier_trusted:
        return Authorization(IntentStatus.REJECTED, False, "untrusted_payment_verifier")
    if not proof.receipt_success:
        return Authorization(IntentStatus.REJECTED, False, "payment_receipt_failed")
    if proof.intent_id != intent.intent_id:
        return Authorization(IntentStatus.REJECTED, False, "intent_id_mismatch")
    if proof.chain_id != intent.chain_id:
        return Authorization(IntentStatus.REJECTED, False, "wrong_payment_chain")
    if proof.asset.lower() != intent.asset.lower():
        return Authorization(IntentStatus.REJECTED, False, "wrong_payment_asset")
    if proof.recipient.lower() != intent.treasury_address.lower():
        return Authorization(IntentStatus.REJECTED, False, "wrong_fee_recipient")
    if proof.amount_atomic < intent.amount_atomic:
        return Authorization(IntentStatus.REJECTED, False, "underpaid")
    if proof.confirmations < minimum_confirmations:
        return Authorization(IntentStatus.PAID, False, "awaiting_confirmations")
    if not proof.tx_hash:
        return Authorization(IntentStatus.REJECTED, False, "missing_payment_tx_hash")
    return Authorization(IntentStatus.AUTHORIZED, True, "prepaid_fee_verified")

def transaction_result_policy(*, submitted: bool, receipt_status: str,
                              service_refund_required: bool) -> dict:
    if not submitted:
        return {"service_fee_refund_due": True, "reason": "not_submitted"}
    if receipt_status != "success" and service_refund_required:
        return {"service_fee_refund_due": True, "reason": "unsuccessful_transaction"}
    return {"service_fee_refund_due": False, "reason": "service_fee_retained_per_terms"}
