#!/usr/bin/env python3
"""Read-only Arbitrum One ERC-20 transfer verification through public JSON-RPC.

This checks that an on-chain successful transaction receipt contains a Transfer
log from the expected token contract to the expected recipient for the exact
raw amount. It does not establish that the payment was governance-authorized.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

CHAIN_ID = 42161
TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
HEX_TX = re.compile(r"^0x[0-9a-fA-F]{64}$")
HEX_ADDRESS = re.compile(r"^0x[0-9a-fA-F]{40}$")


class RPCError(RuntimeError):
    pass


def rpc_call(rpc_url: str, method: str, params: list):
    parsed = urlparse(rpc_url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        raise RPCError("RPC URL must be HTTPS and must not contain embedded credentials")
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    request = Request(rpc_url, data=body, headers={"Content-Type": "application/json",
                                                   "Accept": "application/json",
                                                   "User-Agent": "AEGIS-ReadOnlyVerifier/1.0"})
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        raise RPCError(f"RPC request failed: {type(exc).__name__}") from exc
    if payload.get("error"):
        raise RPCError("RPC returned an error")
    if "result" not in payload:
        raise RPCError("RPC response omitted result")
    return payload["result"]


def _topic_address(address: str) -> str:
    return "0x" + address[2:].lower().rjust(64, "0")


def verify_receipts(receipts: list[dict], rpc_url: str, call=rpc_call, expected_chain_id: int = CHAIN_ID) -> dict:
    """Verify supplied ERC-20 receipt claims against a configured EVM JSON-RPC network."""
    chain_hex = call(rpc_url, "eth_chainId", [])
    try:
        actual_chain = int(chain_hex, 16)
    except (TypeError, ValueError):
        raise RPCError("RPC returned an invalid chain ID")
    if actual_chain != expected_chain_id:
        raise RPCError(f"Wrong network: expected chain ID {expected_chain_id}, received {actual_chain}")

    results = []
    for row in receipts:
        tx_hash = str(row.get("tx_hash") or "")
        token = str(row.get("token_address") or "")
        recipient = str(row.get("recipient") or "")
        amount_raw = str(row.get("amount_raw") or "")
        item = {"tx_hash": tx_hash or None, "status": "NOT_EVALUABLE", "evidence": [],
                "network": ("Arbitrum One" if expected_chain_id == CHAIN_ID else f"EVM chain {expected_chain_id}"), "chain_id": expected_chain_id}
        if not HEX_TX.fullmatch(tx_hash) or not HEX_ADDRESS.fullmatch(token) or not HEX_ADDRESS.fullmatch(recipient):
            item["evidence"].append("invalid transaction hash, token address, or recipient format")
            results.append(item)
            continue
        try:
            expected_amount = int(amount_raw)
            if expected_amount < 0:
                raise ValueError
        except (TypeError, ValueError):
            item["evidence"].append("amount_raw must be a non-negative integer string")
            results.append(item)
            continue

        try:
            receipt = call(rpc_url, "eth_getTransactionReceipt", [tx_hash])
        except RPCError as exc:
            item["status"] = "RPC_ERROR"
            item["evidence"].append(str(exc))
            results.append(item)
            continue
        if receipt is None:
            item["status"] = "UNKNOWN"
            item["evidence"].append("transaction receipt not found on the selected network")
            results.append(item)
            continue
        if str(receipt.get("transactionHash", "")).lower() != tx_hash.lower():
            item["status"] = "RPC_ERROR"
            item["evidence"].append("RPC receipt transaction hash does not match request")
            results.append(item)
            continue
        if receipt.get("status") != "0x1":
            item["status"] = "FAILED_ONCHAIN"
            item["evidence"].append("transaction receipt status is not successful")
            item["block_number"] = receipt.get("blockNumber")
            results.append(item)
            continue

        recipient_topic = _topic_address(recipient)
        matched = []
        for log in receipt.get("logs", []):
            topics = log.get("topics") or []
            if (str(log.get("address", "")).lower() == token.lower()
                    and len(topics) >= 3
                    and str(topics[0]).lower() == TRANSFER_TOPIC
                    and str(topics[2]).lower() == recipient_topic):
                try:
                    value = int(log.get("data", "0x"), 16)
                except (TypeError, ValueError):
                    continue
                if value == expected_amount:
                    matched.append(log)
        item["block_number"] = int(receipt["blockNumber"], 16) if receipt.get("blockNumber") else None
        item["status"] = "VERIFIED_ONCHAIN" if matched else "MISMATCH_ONCHAIN"
        item["matching_transfer_logs"] = len(matched)
        item["evidence"].append(
            "successful on-chain receipt contains exact ERC-20 Transfer event"
            if matched else "no exact token/recipient/amount Transfer event found in successful receipt"
        )
        results.append(item)

    counts = {}
    for item in results:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    return {
        "product": "AEGIS ProofFlow On-chain Verifier",
        "version": "1.0.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "network": ("Arbitrum One" if expected_chain_id == CHAIN_ID else f"EVM chain {expected_chain_id}"),
        "chain_id": expected_chain_id,
        "verification_method": "eth_chainId + eth_getTransactionReceipt + ERC-20 Transfer log matching",
        "read_only": True,
        "transaction_submitted": False,
        "wallet_access": False,
        "counts": counts,
        "results": results,
        "limitations": [
            "Verifies ERC-20 Transfer logs only; native-asset transfers and internal calls are not evaluated.",
            "A matching transfer does not prove governance authorization, payer identity, or legal entitlement.",
            "RPC providers can be unavailable or dishonest; critical cases should be cross-checked with an independent provider or explorer.",
            "Token contract identity and chain are checked against the supplied inputs, not an external token registry.",
            "This is evidence automation, not a security audit or accounting opinion."
        ]
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts", required=True, help="JSON array of sanitized receipt claims")
    parser.add_argument("--rpc-url", default="https://arb1.arbitrum.io/rpc",
                        help="HTTPS JSON-RPC endpoint for the selected EVM network")
    parser.add_argument("--chain-id", type=int, default=CHAIN_ID,
                        help="Expected EVM chain ID (default: 42161 / Arbitrum One)")
    parser.add_argument("--out", default="onchain-verification.json")
    args = parser.parse_args()
    rows = json.loads(Path(args.receipts).read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        parser.error("--receipts must contain a JSON array")
    if args.chain_id <= 0:
        parser.error("--chain-id must be a positive integer")
    try:
        report = verify_receipts(rows, args.rpc_url, expected_chain_id=args.chain_id)
    except RPCError as exc:
        parser.error(str(exc))
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": args.out, "counts": report["counts"], "read_only": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
