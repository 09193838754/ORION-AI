#!/usr/bin/env python3
"""AEGIS ProofFlow Intelligence: explainable, deterministic evidence triage.

This layer prioritizes exceptions from supplied sanitized records. It is not
machine learning, a live monitor, an audit opinion, or a chain data provider.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from proofflow import reconcile
from ingest import load_rows


SEVERITY = {"VERIFIED": 0, "UNKNOWN": 35, "PARTIAL": 65,
            "AMBIGUOUS": 80, "NOT_EVALUABLE": 55}


def analyze(authorizations: list[dict[str, Any]],
            receipts: list[dict[str, Any]]) -> dict[str, Any]:
    """Return a reproducible triage report and explicitly expose orphan receipts."""
    base = reconcile(authorizations, receipts)
    auth_hashes = {str(r.get("tx_hash") or "").strip().lower()
                   for r in authorizations if str(r.get("tx_hash") or "").strip()}
    receipt_hashes = {str(r.get("tx_hash") or "").strip().lower()
                      for r in receipts if str(r.get("tx_hash") or "").strip()}
    orphan_hashes = sorted(receipt_hashes - auth_hashes)
    missing_hash_receipts = [(index, r) for index, r in enumerate(receipts, start=1)\n                             if not str(r.get("tx_hash") or "").strip()]

    queue = []
    for item in base["results"]:
        status = item["status"]
        score = SEVERITY[status]
        if status != "VERIFIED":
            queue.append({
                "priority": "CRITICAL" if score >= 80 else "HIGH" if score >= 60 else "REVIEW",
                "triage_score": score,
                "tx_hash": item["tx_hash"],
                "status": status,
                "why": item["reasons"] + item["differences"],
                "recommended_action": (
                    "Resolve duplicate source rows before reconciliation." if status == "AMBIGUOUS"
                    else "Obtain and independently verify the transaction receipt." if status == "UNKNOWN"
                    else "Review the listed field differences against primary records." if status == "PARTIAL"
                    else "Recover the missing transaction reference from the source authorization."
                ),
            })

    for tx_hash in orphan_hashes:
        queue.append({
            "priority": "HIGH",
            "triage_score": 70,
            "tx_hash": tx_hash,
            "status": "ORPHAN_RECEIPT",
            "why": ["receipt supplied without a matching authorization row"],
            "recommended_action": "Check whether the payment is unauthorized, omitted from the authorization export, or outside this reporting period.",
        })

    for source_row_number, _row in missing_hash_receipts:
        queue.append({
            "priority": "REVIEW",
            "triage_score": 55,
            "tx_hash": None,
            "status": "ORPHAN_RECEIPT_NOT_EVALUABLE",
            "why": ["receipt row has no transaction hash and cannot be matched"],
            "recommended_action": "Recover the transaction hash from the source receipt export; do not infer that payment did or did not occur.",
            "source_row_number": source_row_number,
        })

    queue.sort(key=lambda x: (-x["triage_score"], x["tx_hash"] or "", x.get("source_row_number", 0)))
    total_auth = len(authorizations)
    verified = base["counts"]["VERIFIED"]
    data_quality = round(100 * verified / total_auth, 1) if total_auth else None

    return {
        "product": "AEGIS ProofFlow Intelligence",
        "version": "0.2.0",
        "mode": "deterministic_explainable_triage",
        "read_only": True,
        "live_monitoring": False,
        "live_chain_verification": False,
        "input_summary": {
            "authorization_rows": total_auth,
            "receipt_rows": len(receipts),
            "orphan_receipt_hashes": len(orphan_hashes),
            "receipt_rows_missing_tx_hash": len(missing_hash_receipts),
        },
        "reconciliation_counts": base["counts"],
        "verified_share_pct": data_quality,
        "triage_queue": queue,
        "decision_notes": [
            "Triage scores are rule-based priorities, not probabilities of fraud or loss.",
            "A VERIFIED match only means supplied fields agree; it does not prove governance legitimacy.",
            "An orphan receipt is an exception for review, not proof of unauthorized spending.",
            "No RPC, explorer, wallet, signing, or transaction endpoint is contacted.",
        ],
        "reconciliation": base,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorizations", required=True)
    parser.add_argument("--receipts", required=True)
    parser.add_argument("--out", default="proofflow-intelligence.json")
    args = parser.parse_args()
    try:
        auth = load_rows(args.authorizations, "authorizations")
        receipts = load_rows(args.receipts, "receipts")
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        parser.error(str(exc))
    report = analyze(auth, receipts)
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": args.out,
        "queue_items": len(report["triage_queue"]),
        "verified_share_pct": report["verified_share_pct"],
        "live_monitoring": False,
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
