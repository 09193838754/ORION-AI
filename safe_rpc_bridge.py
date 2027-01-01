#!/usr/bin/env python3
"""Conservative bridge from Safe Transaction Service records to AEGIS dual-RPC claims.

Only explicit ERC-20 transfer rows are normalized. No token decimals, symbols,
authorization, or payment success are inferred from Safe indexer data.
"""
from __future__ import annotations
import hashlib, json
from typing import Any
from rpc_dual_verifier import verify_receipts_dual

def _text(value: Any) -> str:
    return str(value).strip() if value is not None else ""

def _raw_amount(value: Any) -> str | None:
    raw = _text(value)
    if not raw or not raw.isdigit(): return None
    return str(int(raw))

def _digest(value: dict[str, Any]) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()

def normalize_safe_transfers(safe_report: dict[str, Any], authorizations: list[dict[str, Any]]) -> dict[str, Any]:
    """Normalize documented Safe v2 flat transfer rows and compatible nested fixtures."""
    source = safe_report.get("source") or {}
    if source.get("chain_id") != 42161 or source.get("network") != "Arbitrum One":
        raise ValueError("Safe snapshot must explicitly identify Arbitrum One chain ID 42161")
    records = safe_report.get("records")
    if not isinstance(records, list) or any(not isinstance(x, dict) for x in records):
        raise ValueError("Safe snapshot records must be an array of objects")

    auth_by_hash: dict[str, list[dict[str, Any]]] = {}
    for row in authorizations:
        tx_hash = _text(row.get("tx_hash")).lower()
        if tx_hash:
            auth_by_hash.setdefault(tx_hash, []).append(row)

    claims, exceptions, transfer_count = [], [], 0
    for record_index, record in enumerate(records):
        tx_hash = _text(record.get("transactionHash") or record.get("txHash")).lower()
        tx_type = _text(record.get("tx_type")).upper()
        nested = record.get("transfers")

        # Safe v2 all-transactions can return incoming transfers as their own
        # ETHEREUM_TRANSACTION records rather than embedding a transfers array.
        if isinstance(nested, list):
            transfer_rows = [(i, item, "nested") for i, item in enumerate(nested)]
        elif tx_type == "ETHEREUM_TRANSACTION":
            transfer_rows = [(0, record, "flat")]
        else:
            exceptions.append({"status": "NO_TRANSFER_DETAILS", "tx_hash": tx_hash or None,
                "safe_record_index": record_index,
                "reason": "Record is not a documented transfer row and has no explicit transfers array"})
            continue

        for transfer_index, transfer, layout in transfer_rows:
            if not isinstance(transfer, dict):
                exceptions.append({"status": "MALFORMED_TRANSFER", "tx_hash": tx_hash or None,
                    "safe_record_index": record_index, "transfer_index": transfer_index})
                continue
            transfer_type = _text(transfer.get("type") or transfer.get("transferType")).upper()
            if transfer_type not in {"ERC20", "ERC20_TRANSFER"}:
                exceptions.append({"status": "UNSUPPORTED_TRANSFER_TYPE", "tx_hash": tx_hash or None,
                    "safe_record_index": record_index, "transfer_index": transfer_index,
                    "transfer_type": transfer_type or None})
                continue
            transfer_count += 1
            transfer_hash = _text(transfer.get("transactionHash") or transfer.get("txHash") or tx_hash).lower()
            token = _text(transfer.get("tokenAddress") or transfer.get("token_address")).lower()
            sender = _text(transfer.get("from") or transfer.get("sender")).lower()
            recipient = _text(transfer.get("to") or transfer.get("recipient")).lower()
            amount_value = transfer.get("value") if "value" in transfer else transfer.get("amount")
            amount = _raw_amount(amount_value)
            base = {"tx_hash": transfer_hash or None, "safe_record_index": record_index,
                "transfer_index": transfer_index, "record_layout": layout,
                "safe_record_sha256": _digest(record)}
            if not transfer_hash or not token or not sender or not recipient or amount is None:
                exceptions.append({**base, "status": "NOT_EVALUABLE",
                    "reason": "Safe transfer lacks a valid tx hash, token, sender, recipient, or integer raw value"})
                continue
            auth_rows = auth_by_hash.get(transfer_hash, [])
            if len(auth_rows) != 1:
                exceptions.append({**base, "status": "ORPHAN_TRANSFER" if not auth_rows else "AMBIGUOUS_AUTHORIZATION",
                    "reason": "No unique authorization row matches this transaction hash",
                    "authorization_matches": len(auth_rows)})
                continue
            auth = auth_rows[0]
            expected = {"token_address": _text(auth.get("token_address")).lower(),
                "recipient": _text(auth.get("recipient")).lower(),
                "amount_raw": _raw_amount(auth.get("amount_raw")),
                "sender": _text(auth.get("sender") or auth.get("from_address")).lower()}
            observed = {"token_address": token, "recipient": recipient, "amount_raw": amount, "sender": sender}
            differences = [key for key, value in expected.items() if value and value != observed[key]]
            if differences:
                exceptions.append({**base, "status": "SAFE_AUTHORIZATION_MISMATCH",
                    "reason": "Safe-indexed transfer fields differ from the unique authorization",
                    "differences": differences, "expected": expected, "observed": observed})
                continue
            if not all((expected["token_address"], expected["recipient"], expected["amount_raw"])):
                exceptions.append({**base, "status": "AUTHORIZATION_INCOMPLETE",
                    "reason": "Authorization must specify token, recipient, and canonical raw amount"})
                continue
            claims.append({"tx_hash": transfer_hash, "token_address": expected["token_address"],
                "recipient": expected["recipient"], "amount_raw": expected["amount_raw"],
                **({"sender": expected["sender"]} if expected["sender"] else {}),
                "chain_id": 42161, "safe_record_sha256": _digest(record),
                "safe_transfer_index": transfer_index, "safe_indexer_agrees": True,
                "safe_record_layout": layout})

    return {"product": "AEGIS Safe-to-RPC Evidence Bridge", "version": "0.2.0",
        "source_provider": source.get("provider"), "source_chain_id": 42161, "read_only": True,
        "claims_ready_for_dual_rpc": claims, "exceptions": exceptions,
        "summary": {"safe_records": len(records), "erc20_transfers_seen": transfer_count,
            "claims_ready": len(claims), "exceptions": len(exceptions)},
        "limitations": [
            "Safe Transaction Service is an indexer; its transfer fields are not independent chain receipts.",
            "The adapter accepts explicit ERC20 transfer records only, including flat ETHEREUM_TRANSACTION records and nested test fixtures.",
            "Native, NFT, internal-call, and bridge transfers are excluded.",
            "A unique transaction-hash match is not proof of governance authorization.",
            "The bridge does not infer token decimals, symbols, or USD value.",
            "Claims require a separate two-endpoint RPC check and human review; distinct URLs do not prove independent operators."]}

def verify_safe_snapshot(safe_report, authorizations, primary_rpc_url, secondary_rpc_url,
                         primary_call=None, secondary_call=None, min_confirmations=12):
    normalized = normalize_safe_transfers(safe_report, authorizations)
    claims = normalized["claims_ready_for_dual_rpc"]
    if not claims:
        return {"normalization":normalized,"dual_rpc":None,"status":"NO_CLAIMS_READY","read_only":True}
    kwargs = {"expected_chain_id":42161,"min_confirmations":min_confirmations}
    if primary_call is not None: kwargs["primary_call"] = primary_call
    if secondary_call is not None: kwargs["secondary_call"] = secondary_call
    dual = verify_receipts_dual(claims,primary_rpc_url,secondary_rpc_url,**kwargs)
    return {"normalization":normalized,"dual_rpc":dual,"status":"REQUIRES_HUMAN_REVIEW","read_only":True,
        "note":"Even DUAL_PROVIDER_CONFIRMED proves only matching on-chain ERC-20 event evidence under the configured policy; authorization legitimacy remains separate."}
