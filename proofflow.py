#!/usr/bin/env python3
"""AEGIS ProofFlow: deterministic, read-only DAO treasury evidence matching.

Input is sanitized JSON exported by the operator. This module does not call RPCs,
connect wallets, sign, submit, or move transactions. VERIFIED means the supplied
authorization and independently obtained receipt fields agree; it is not an audit
opinion or proof that the authorization itself was legitimate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

ARBITRUM_ONE_CHAIN_ID = "42161"
MATCH_FIELDS = ("chain_id", "token_address", "recipient", "amount_raw")


def _norm(value: Any) -> str:
    return str(value if value is not None else "").strip().lower()


def _canonical_hash(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def reconcile(authorizations: list[dict[str, Any]],
              receipts: list[dict[str, Any]]) -> dict[str, Any]:
    """Match authorization rows to supplied receipt rows using exact tx hash.

    Required authorization keys: authorization_id, tx_hash, chain_id,
    token_address, recipient, amount_raw.
    Required receipt keys: tx_hash, chain_id, token_address, recipient,
    amount_raw, block_number, success.
    """
    auth_by_hash: dict[str, list[dict[str, Any]]] = {}
    receipt_by_hash: dict[str, list[dict[str, Any]]] = {}
    for row in authorizations:
        auth_by_hash.setdefault(_norm(row.get("tx_hash")), []).append(row)
    for row in receipts:
        receipt_by_hash.setdefault(_norm(row.get("tx_hash")), []).append(row)

    results = []
    for tx_hash in sorted(auth_by_hash):
        auth_rows = auth_by_hash[tx_hash]
        chain_receipts = receipt_by_hash.get(tx_hash, [])
        status = "UNKNOWN"
        reasons: list[str] = []
        differences: list[str] = []
        if not tx_hash:
            status, reasons = "NOT_EVALUABLE", ["missing transaction hash"]
        elif len(auth_rows) != 1 or len(chain_receipts) > 1:
            status, reasons = "AMBIGUOUS", ["duplicate authorization or receipt hash"]
        elif not chain_receipts:
            status, reasons = "UNKNOWN", ["no receipt supplied; absence is not proof of non-payment"]
        else:
            auth, receipt = auth_rows[0], chain_receipts[0]
            for field in MATCH_FIELDS:
                if _norm(auth.get(field)) != _norm(receipt.get(field)):
                    differences.append(field)
            if _norm(receipt.get("chain_id")) != ARBITRUM_ONE_CHAIN_ID:
                differences.append("expected_chain_id_42161")
            try:
                block_number = int(receipt.get("block_number"))
                if block_number <= 0:
                    raise ValueError
            except (TypeError, ValueError):
                differences.append("invalid_block_number")
            success = receipt.get("success") is True
            if not success:
                differences.append("receipt_not_confirmed_success")
            if differences:
                status, reasons = "PARTIAL", ["receipt exists but required fields do not fully agree"]
            else:
                status, reasons = "VERIFIED", ["supplied authorization and receipt fields match"]

        record = {
            "authorization_id": auth_rows[0].get("authorization_id") if auth_rows else None,
            "tx_hash": tx_hash or None,
            "status": status,
            "reasons": reasons,
            "differences": sorted(set(differences)),
            "source_scope": "operator-supplied sanitized records; no live RPC verification performed",
        }
        record["evidence_sha256"] = _canonical_hash(record)
        results.append(record)

    return {
        "product": "AEGIS ProofFlow",
        "version": "0.1.0",
        "network": "Arbitrum One",
        "chain_id": ARBITRUM_ONE_CHAIN_ID,
        "read_only": True,
        "live_chain_verification": False,
        "counts": {key: sum(1 for item in results if item["status"] == key)
                   for key in ("VERIFIED", "PARTIAL", "AMBIGUOUS", "UNKNOWN", "NOT_EVALUABLE")},
        "results": results,
        "limitations": [
            "Receipt data is supplied by the operator and is not fetched from an RPC or explorer.",
            "A matching receipt does not prove legal or governance authorization.",
            "UNKNOWN is not evidence that a payment did not occur.",
            "This output is an evidence workpaper, not an audit opinion or accounting advice.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorizations", required=True, help="JSON file containing an array of authorization rows")
    parser.add_argument("--receipts", required=True, help="JSON file containing an array of receipt rows")
    parser.add_argument("--out", default="proofflow-report.json")
    args = parser.parse_args()
    authorizations = json.loads(Path(args.authorizations).read_text(encoding="utf-8"))
    receipts = json.loads(Path(args.receipts).read_text(encoding="utf-8"))
    if not isinstance(authorizations, list) or not isinstance(receipts, list):
        parser.error("both input files must contain JSON arrays")
    report = reconcile(authorizations, receipts)
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": args.out, "counts": report["counts"], "live_chain_verification": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
