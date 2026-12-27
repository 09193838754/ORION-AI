#!/usr/bin/env python3
"""Read-only EVM ERC-20 transfer evidence checker for AEGIS Lost Asset Intelligence.

This module verifies operator-supplied transaction candidates. It does not discover
owners, infer abandonment, access wallets, sign, or submit transactions.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.request import Request, urlopen

TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
HEX32 = re.compile(r"^0x[0-9a-fA-F]{64}$")
ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")


class CandidateError(ValueError):
    pass


def rpc_call(url: str, method: str, params: list):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = Request(url, data=body, headers={"Content-Type": "application/json", "Accept": "application/json"})
    with urlopen(req, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("error"):
        raise RuntimeError("RPC returned an error")
    if "result" not in payload:
        raise RuntimeError("Malformed RPC response")
    return payload["result"]


def _address_topic(address: str) -> str:
    return "0x" + address[2:].lower().rjust(64, "0")


def analyze_candidate(candidate: dict, rpc_url: str, min_confirmations: int = 12) -> dict:
    required = ("chain_id", "tx_hash", "token_address", "recipient", "amount_raw")
    if not isinstance(candidate, dict) or any(k not in candidate for k in required):
        raise CandidateError("candidate is missing a required field")
    try:
        chain_id = int(candidate["chain_id"])
        amount_raw = int(str(candidate["amount_raw"]))
    except (TypeError, ValueError):
        raise CandidateError("chain_id and amount_raw must be integers") from None
    if chain_id <= 0 or amount_raw < 0:
        raise CandidateError("chain_id must be positive and amount_raw non-negative")
    tx_hash = str(candidate["tx_hash"])
    token = str(candidate["token_address"])
    recipient = str(candidate["recipient"])
    if not HEX32.fullmatch(tx_hash):
        raise CandidateError("tx_hash must be a 32-byte hex value")
    if not ADDRESS.fullmatch(token) or not ADDRESS.fullmatch(recipient):
        raise CandidateError("token_address and recipient must be 20-byte hex addresses")
    if not rpc_url.startswith("https://"):
        raise CandidateError("RPC endpoint must use HTTPS")

    actual_chain = int(rpc_call(rpc_url, "eth_chainId", []), 16)
    if actual_chain != chain_id:
        return {"status": "NO_MATCH_OR_INCOMPLETE_EVIDENCE", "reason": "CHAIN_ID_MISMATCH",
                "expected_chain_id": chain_id, "observed_chain_id": actual_chain,
                "ownership_proven": False, "company_entitlement_proven": False}

    receipt = rpc_call(rpc_url, "eth_getTransactionReceipt", [tx_hash])
    if receipt is None:
        return {"status": "NO_MATCH_OR_INCOMPLETE_EVIDENCE", "reason": "RECEIPT_NOT_FOUND",
                "ownership_proven": False, "company_entitlement_proven": False}
    if receipt.get("status") != "0x1":
        return {"status": "NO_MATCH_OR_INCOMPLETE_EVIDENCE", "reason": "TRANSACTION_NOT_SUCCESSFUL",
                "block_number": receipt.get("blockNumber"),
                "ownership_proven": False, "company_entitlement_proven": False}

    expected_to = _address_topic(recipient)[2:].lower()
    expected_amount = hex(amount_raw)
    matches = []
    for log in receipt.get("logs", []):
        topics = log.get("topics") or []
        if (str(log.get("address", "")).lower() == token.lower()
                and len(topics) >= 3
                and str(topics[0]).lower() == TRANSFER_TOPIC
                and str(topics[2]).lower().removeprefix("0x") == expected_to
                and int(str(log.get("data", "0x0")), 16) == amount_raw):
            matches.append(log)

    if not matches:
        return {"status": "NO_MATCH_OR_INCOMPLETE_EVIDENCE", "reason": "NO_EXACT_ERC20_TRANSFER_MATCH",
                "block_number": receipt.get("blockNumber"),
                "ownership_proven": False, "company_entitlement_proven": False}

    latest = int(rpc_call(rpc_url, "eth_blockNumber", []), 16)
    block = int(receipt["blockNumber"], 16)
    confirmations = max(0, latest - block + 1)
    return {
        "status": "EVIDENCE_MATCHED_NEEDS_OWNERSHIP_REVIEW",
        "reason": "EXACT_ERC20_TRANSFER_EVENT_OBSERVED",
        "chain_id": chain_id,
        "tx_hash": tx_hash,
        "token_address": token,
        "recipient": recipient,
        "amount_raw": str(amount_raw),
        "block_number": block,
        "block_hash": receipt.get("blockHash"),
        "confirmations": confirmations,
        "confirmation_threshold_met": confirmations >= min_confirmations,
        "matching_transfer_logs": len(matches),
        "ownership_proven": False,
        "company_entitlement_proven": False,
        "next_step": "Verify claimant authority and official recovery route; do not transfer assets based on this report."
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSON array of operator-supplied candidate transfers")
    parser.add_argument("--rpc-url", required=True, help="HTTPS read-only EVM JSON-RPC endpoint")
    parser.add_argument("--min-confirmations", type=int, default=12)
    parser.add_argument("--out", default="lostasset-report.json")
    args = parser.parse_args()
    if args.min_confirmations < 1:
        parser.error("--min-confirmations must be at least 1")
    try:
        candidates = json.loads(Path(args.input).read_text(encoding="utf-8"))
        if not isinstance(candidates, list):
            raise CandidateError("input must be a JSON array")
        results = []
        for index, item in enumerate(candidates):
            try:
                result = analyze_candidate(item, args.rpc_url, args.min_confirmations)
            except (CandidateError, RuntimeError, OSError, ValueError) as exc:
                result = {"status": "RPC_OR_INPUT_ERROR", "reason": str(exc)}
            result["candidate_index"] = index
            results.append(result)
        payload = {
            "product": "AEGIS Lost Asset Intelligence",
            "mode": "READ_ONLY",
            "candidate_count": len(results),
            "results": results,
            "limitations": [
                "Only operator-supplied ERC-20 transaction hashes are checked; this is not a chain-wide wallet scanner.",
                "An observed transfer does not prove wallet ownership, mistaken transfer, recoverability, abandonment, or company entitlement.",
                "No private keys, wallet connections, signatures, or transactions are used."
            ]
        }
        Path(args.out).write_text(json.dumps(payload, indent=2), encoding="utf-8")
        print(json.dumps({"out": args.out, "candidate_count": len(results)}, indent=2))
        return 0
    except (OSError, json.JSONDecodeError, CandidateError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
