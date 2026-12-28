#!/usr/bin/env python3
"""Evidence-first triage for AEGIS contract-recipient leads.

This module classifies scanner output without inferring ownership, abandonment,
recoverability, or company entitlement. Known-contract labels require an
operator-maintained, chain-specific registry with provenance metadata.
"""
from __future__ import annotations

import re
from datetime import date

ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")
SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")


class TriageError(ValueError):
    """Raised when lead or registry input is malformed."""


def _validate_registry(entries: list[dict]) -> dict:
    if not isinstance(entries, list):
        raise TriageError("known_contracts must be an array")
    registry = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise TriageError("each known-contract entry must be an object")
        try:
            chain_id = int(entry["chain_id"])
            address = str(entry["address"])
            name = str(entry["name"]).strip()
            category = str(entry["category"]).strip()
            source_url = str(entry["source_url"])
            checked_on = str(entry["checked_on"])
            source_sha256 = str(entry["source_sha256"])
        except (KeyError, TypeError, ValueError):
            raise TriageError(
                "registry entry requires chain_id, address, name, category, "
                "source_url, checked_on and source_sha256"
            ) from None
        if chain_id <= 0 or not ADDRESS.fullmatch(address):
            raise TriageError("invalid chain_id or contract address")
        if not name or len(name) > 100 or not category or len(category) > 60:
            raise TriageError("name/category must be non-empty and bounded")
        if not source_url.startswith("https://"):
            raise TriageError("registry source_url must use HTTPS")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", checked_on):
            raise TriageError("checked_on must use YYYY-MM-DD")
        try:
            date.fromisoformat(checked_on)
        except ValueError:
            raise TriageError("checked_on is not a valid calendar date") from None
        if not SHA256.fullmatch(source_sha256):
            raise TriageError("source_sha256 must be a 32-byte SHA-256 digest")
        key = (chain_id, address.lower())
        if key in registry:
            raise TriageError("duplicate chain-specific contract registry entry")
        registry[key] = {
            "name": name,
            "category": category,
            "source_url": source_url,
            "checked_on": checked_on,
            "source_sha256": source_sha256.lower(),
        }
    return registry


def triage_candidate_leads(candidate_leads: list[dict], chain_id: int,
                           known_contracts: list[dict] | None = None) -> dict:
    """Remove zero-value items from financial leads and annotate known contracts.

    Non-zero leads are retained as review leads. A registry match only labels
    the contract; it does not assert that the transfer was normal, safe, lost,
    recoverable, owned by a claimant, or claimable by AEGIS.
    """
    if not isinstance(candidate_leads, list):
        raise TriageError("candidate_leads must be an array")
    try:
        chain_id = int(chain_id)
    except (TypeError, ValueError):
        raise TriageError("chain_id must be a positive integer") from None
    if chain_id <= 0:
        raise TriageError("chain_id must be a positive integer")

    registry = _validate_registry(known_contracts or [])
    retained = []
    excluded_zero = []
    known_excluded = []
    malformed = []

    for index, lead in enumerate(candidate_leads):
        if not isinstance(lead, dict):
            malformed.append({"index": index, "reason": "lead is not an object"})
            continue
        address = str(lead.get("recipient_contract", ""))
        if not ADDRESS.fullmatch(address):
            malformed.append({"index": index, "reason": "invalid recipient_contract"})
            continue
        try:
            amount = int(str(lead.get("amount_raw", "")))
        except (TypeError, ValueError):
            malformed.append({"index": index, "reason": "invalid amount_raw"})
            continue
        if amount < 0:
            malformed.append({"index": index, "reason": "negative amount_raw"})
            continue
        item = dict(lead)
        item["chain_id"] = chain_id
        item["ownership_proven"] = False
        item["recoverability_proven"] = False
        item["company_entitlement_proven"] = False
        item["financial_review_eligible"] = amount > 0

        if amount == 0:
            item["triage_status"] = "ZERO_VALUE_EXCLUDED"
            item["triage_reason"] = "Zero-value Transfer event; excluded from financial lead queue."
            excluded_zero.append(item)
            continue

        known = registry.get((chain_id, address.lower()))
        if known:
            item["triage_status"] = "KNOWN_CONTRACT_REVIEW"
            item["known_contract"] = known
            item["triage_reason"] = (
                "Address matches an operator-curated registry entry; this is a label, "
                "not proof that the transfer is ordinary or that assets are recoverable."
            )
        else:
            item["triage_status"] = "UNCLASSIFIED_CONTRACT_REVIEW"
            item["known_contract"] = None
            item["triage_reason"] = (
                "No chain-specific verified registry match; manual investigation required."
            )
        if known:
            item["triage_status"] = "KNOWN_PROTOCOL_EXCLUDED"
            item["financial_review_eligible"] = False
            item["triage_reason"] = (
                "Address matches a provenance-recorded known protocol contract; "
                "excluded from the lost-asset candidate queue, but retained for audit. "
                "This label does not prove the specific transfer was intended or legitimate."
            )
            known_excluded.append(item)
        else:
            retained.append(item)

    return {
        "product": "AEGIS PR19 Known-Contract Filter",
        "mode": "READ_ONLY",
        "chain_id": chain_id,
        "input_count": len(candidate_leads),
        "financial_review_lead_count": len(retained),
        "known_contract_excluded_count": len(known_excluded),
        "zero_value_excluded_count": len(excluded_zero),
        "malformed_count": len(malformed),
        "financial_review_leads": retained,
        "known_contract_excluded": known_excluded,
        "zero_value_excluded": excluded_zero,
        "malformed_items": malformed,
        "limitations": [
            "A contract-recipient event is not proof of lost, abandoned, stuck, or recoverable assets.",
            "Known-contract exclusions depend on operator-curated evidence records and may become stale; excluded items remain visible for audit.",
            "Registry matching does not prove that a specific transfer was legitimate or intended.",
            "No ownership, claimant authority, legal entitlement, or company entitlement is inferred.",
            "No wallet, private key, signature, transaction, or asset transfer is used.",
            "Current token balance and later outflows are not evaluated by this triage-only module.",
            "Known-contract exclusion is a queue-management decision, not a finding of ownership, intent, or legal status."
        ]
    }
