"""Dual-endpoint agreement wrapper for AEGIS Settlement Truth Layer."""
from __future__ import annotations

import datetime as dt
from urllib.parse import urlparse

from rpc_verifier import CHAIN_ID, RPCError, rpc_call, verify_receipts, _network_name


def _safe_provider_label(url: str, label: str) -> str:
    """Return a fixed label; never echo endpoint paths, query keys, or credentials."""
    parsed = urlparse(url)
    return f"{label} ({parsed.scheme} endpoint configured)"


def verify_receipts_dual(
    receipts, primary_rpc_url, secondary_rpc_url,
    primary_call=rpc_call, secondary_call=rpc_call,
    expected_chain_id=CHAIN_ID, min_confirmations=12,
):
    """Compare evidence from two configured HTTPS endpoints.

    Different URLs do not establish different operators or independent consensus.
    """
    parsed_urls = [urlparse(primary_rpc_url), urlparse(secondary_rpc_url)]
    for parsed in parsed_urls:
        if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
            raise RPCError("Both RPC URLs must be HTTPS and contain no embedded credentials")
    normalized_urls = [u.rstrip("/").lower() for u in (primary_rpc_url, secondary_rpc_url)]
    if normalized_urls[0] == normalized_urls[1]:
        raise ValueError("Primary and secondary RPC URLs must differ")

    primary = verify_receipts(
        receipts, primary_rpc_url, primary_call, expected_chain_id, min_confirmations
    )
    secondary = verify_receipts(
        receipts, secondary_rpc_url, secondary_call, expected_chain_id, min_confirmations
    )
    if len(primary["results"]) != len(secondary["results"]):
        raise RPCError("Provider result lengths differ; refusing positional comparison")

    results = []
    for x, y in zip(primary["results"], secondary["results"]):
        same_block = (
            x.get("block_number") is not None
            and x.get("block_number") == y.get("block_number")
            and bool(x.get("block_hash"))
            and str(x.get("block_hash")).lower() == str(y.get("block_hash")).lower()
        )
        mature = (
            x["status"] == "CONFIRMATION_THRESHOLD_MET"
            and y["status"] == "CONFIRMATION_THRESHOLD_MET"
        )
        if mature and same_block:
            status = "DUAL_ENDPOINT_CONFIRMED"
            evidence = [
                "both configured endpoints matched the exact transfer and confirmation threshold",
                "both endpoints returned the same receipt block number and hash",
                "endpoint agreement does not establish independent operators or consensus",
            ]
        elif x["status"] == y["status"] == "PENDING_CONFIRMATIONS" and same_block:
            status = "PENDING_CONFIRMATIONS"
            evidence = ["both endpoints agree on the receipt block; confirmation threshold is not met"]
        elif x["status"] == y["status"] and x["status"] in (
            "UNKNOWN", "FAILED_ONCHAIN", "MISMATCH_ONCHAIN", "NOT_EVALUABLE"
        ):
            status = x["status"]
            evidence = ["both configured endpoints returned the same status; this is not proof of independent consensus"]
        elif x["status"] != y["status"] or (
            x.get("block_hash") and y.get("block_hash") and not same_block
        ):
            status = "PROVIDER_DISAGREEMENT"
            evidence = ["endpoint results differ; do not treat as confirmed"]
        else:
            status = "INSUFFICIENT_PROVIDER_EVIDENCE"
            evidence = ["two-endpoint agreement policy was not satisfied; do not treat as confirmed"]
        results.append({
            "tx_hash": x.get("tx_hash"),
            "status": status,
            "primary": x,
            "secondary": y,
            "same_receipt_block": same_block,
            "evidence": evidence,
        })

    counts = {}
    for item in results:
        counts[item["status"]] = counts.get(item["status"], 0) + 1

    return {
        "product": "AEGIS Settlement Truth Layer",
        "version": "1.2.1",
        "policy_version": "evm-erc20-dual-endpoint-agreement-v2",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "network": _network_name(expected_chain_id),
        "chain_id": expected_chain_id,
        "verification_method": "two configured HTTPS JSON-RPC endpoints with exact event, block-hash and confirmation agreement",
        "min_confirmations": min_confirmations,
        "read_only": True,
        "transaction_submitted": False,
        "wallet_access": False,
        "independent_rpc_agreement": False,
        "two_endpoint_agreement": True,
        "provider_count": 2,
        "provider_labels": [
            _safe_provider_label(primary_rpc_url, "Primary"),
            _safe_provider_label(secondary_rpc_url, "Secondary"),
        ],
        "counts": counts,
        "results": results,
        "limitations": [
            "Different endpoint URLs do not prove different operators, infrastructure, data sources, or independent consensus.",
            "A confirmation threshold is operational policy, not protocol finality.",
            "Only ERC-20 Transfer logs are evaluated; native transfers, internal calls and bridge-specific settlement are not evaluated.",
            "A matching event does not prove governance authorization, payer identity, or legal entitlement.",
            "Endpoint labels are shown instead of URLs to avoid leaking API keys embedded in URL paths or query strings.",
            "This is evidence automation, not an audit opinion or security certification.",
        ],
    }
