"""Dual-endpoint agreement wrapper for AEGIS Settlement Truth Layer."""
from __future__ import annotations
from urllib.parse import urlparse
from rpc_verifier import CHAIN_ID, RPCError, rpc_call, verify_receipts, _network_name
import datetime as dt


def _safe_endpoint_label(url):
    """Return host identity only; never persist endpoint paths or query tokens."""
    parsed = urlparse(url)
    host = (parsed.hostname or "unknown-host").lower()
    return f"{host}:{parsed.port}" if parsed.port else host

def verify_receipts_dual(receipts, primary_rpc_url, secondary_rpc_url, primary_call=rpc_call, secondary_call=rpc_call, expected_chain_id=CHAIN_ID, min_confirmations=12):
    """Require exact receipt evidence from two separately configured HTTPS RPC URLs.
    Distinct URLs do not prove distinct operators or independent consensus.
    """
    p, s = urlparse(primary_rpc_url), urlparse(secondary_rpc_url)
    for u in (p, s):
        if u.scheme != "https" or not u.netloc or u.username or u.password:
            raise RPCError("Both RPC URLs must be HTTPS and contain no embedded credentials")
    if primary_rpc_url.rstrip("/").lower() == secondary_rpc_url.rstrip("/").lower():
        raise ValueError("Primary and secondary RPC URLs must differ")
    a = verify_receipts(receipts, primary_rpc_url, primary_call, expected_chain_id, min_confirmations)
    b = verify_receipts(receipts, secondary_rpc_url, secondary_call, expected_chain_id, min_confirmations)
    results = []
    for x, y in zip(a["results"], b["results"]):
        same_block = x.get("block_number") is not None and x.get("block_number") == y.get("block_number") and bool(x.get("block_hash")) and str(x.get("block_hash")).lower() == str(y.get("block_hash")).lower()
        mature = x["status"] == "CONFIRMATION_THRESHOLD_MET" and y["status"] == "CONFIRMATION_THRESHOLD_MET"
        if mature and same_block:
            status = "DUAL_PROVIDER_CONFIRMED"
            evidence = ["both endpoints matched the exact transfer and confirmation threshold", "both endpoints returned the same receipt block number and hash"]
        elif x["status"] == y["status"] == "PENDING_CONFIRMATIONS" and same_block:
            status = "PENDING_CONFIRMATIONS"
            evidence = ["both endpoints agree on the receipt block; confirmation threshold is not met"]
        elif x["status"] == y["status"] and x["status"] in ("UNKNOWN", "FAILED_ONCHAIN", "MISMATCH_ONCHAIN", "NOT_EVALUABLE") and same_block:
            status = x["status"]
            evidence = ["both endpoints returned the same non-positive or non-evaluable status"]
        elif x["status"] != y["status"] or (x.get("block_hash") and y.get("block_hash") and not same_block):
            status = "PROVIDER_DISAGREEMENT"
            evidence = ["provider results differ; do not treat as confirmed"]
        else:
            status = "INSUFFICIENT_PROVIDER_EVIDENCE"
            evidence = ["two-provider agreement policy was not satisfied; do not treat as confirmed"]
        results.append({"tx_hash": x.get("tx_hash"), "status": status, "primary": x, "secondary": y, "same_receipt_block": same_block, "evidence": evidence})
    counts = {}
    for item in results:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    return {"product": "AEGIS Settlement Truth Layer", "version": "1.2.0", "policy_version": "evm-erc20-dual-rpc-agreement-v1", "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(), "network": _network_name(expected_chain_id), "chain_id": expected_chain_id, "verification_method": "two separately configured HTTPS JSON-RPC endpoints with exact event, block-hash and confirmation agreement", "min_confirmations": min_confirmations, "read_only": True, "transaction_submitted": False, "wallet_access": False, "independent_rpc_agreement": False, "two_endpoint_verification": True, "independent_provider_identity_verified": False, "provider_count": 2, "provider_endpoints": [_safe_endpoint_label(primary_rpc_url), _safe_endpoint_label(secondary_rpc_url)], "counts": counts, "results": results, "limitations": ["Different endpoint URLs do not prove different operators, infrastructure, data sources, or independent consensus.", "A confirmation threshold is operational policy, not protocol finality.", "Only ERC-20 Transfer logs are evaluated; native transfers, internal calls and bridge-specific settlement are not evaluated.", "A matching event does not prove governance authorization, payer identity, or legal entitlement.", "This is evidence automation, not an audit opinion or security certification."]}
