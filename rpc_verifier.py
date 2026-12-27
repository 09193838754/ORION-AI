#!/usr/bin/env python3
"""Read-only EVM ERC-20 settlement evidence verifier.

Checks chain identity, receipt inclusion, exact Transfer fields, block-hash
consistency, and a configurable confirmation threshold. A threshold is NOT a
protocol-finality guarantee. This tool never signs or submits transactions.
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
                                                   "User-Agent": "AEGIS-SettlementTruth/1.1"})
    try:
        with urlopen(request, timeout=20) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (URLError, TimeoutError, ValueError, OSError) as exc:
        raise RPCError(f"RPC request failed: {type(exc).__name__}") from exc
    if not isinstance(payload, dict) or payload.get("error") or "result" not in payload:
        raise RPCError("RPC returned an error or omitted result")
    return payload["result"]


def _topic_address(address: str) -> str:
    return "0x" + address[2:].lower().rjust(64, "0")


def _hex_int(value, field: str) -> int:
    if not isinstance(value, str) or not value.startswith("0x"):
        raise RPCError(f"RPC returned invalid {field}")
    try:
        return int(value, 16)
    except ValueError as exc:
        raise RPCError(f"RPC returned invalid {field}") from exc


def _network_name(chain_id: int) -> str:
    return "Arbitrum One" if chain_id == CHAIN_ID else f"EVM chain {chain_id}"


def verify_receipts(
    receipts: list[dict],
    rpc_url: str,
    call=rpc_call,
    expected_chain_id: int = CHAIN_ID,
    min_confirmations: int = 12,
) -> dict:
    """Verify ERC-20 transfer evidence and block consistency on one EVM RPC."""
    if expected_chain_id <= 0:
        raise ValueError("expected_chain_id must be positive")
    if min_confirmations < 0:
        raise ValueError("min_confirmations must be non-negative")

    actual_chain = _hex_int(call(rpc_url, "eth_chainId", []), "chain ID")
    if actual_chain != expected_chain_id:
        raise RPCError(f"Wrong network: expected chain ID {expected_chain_id}, received {actual_chain}")

    results = []
    for row in receipts:
        tx_hash = str(row.get("tx_hash") or "")
        token = str(row.get("token_address") or "")
        recipient = str(row.get("recipient") or "")
        expected_sender = str(row.get("sender") or row.get("from_address") or "")
        amount_raw = str(row.get("amount_raw") or "")
        item = {
            "tx_hash": tx_hash or None,
            "status": "NOT_EVALUABLE",
            "evidence": [],
            "network": _network_name(expected_chain_id),
            "chain_id": expected_chain_id,
            "provider_count": 1,
            "canonicality_checked": False,
            "confirmation_threshold": min_confirmations,
            "confirmations": None,
        }
        if (not HEX_TX.fullmatch(tx_hash) or not HEX_ADDRESS.fullmatch(token)
                or not HEX_ADDRESS.fullmatch(recipient)
                or (expected_sender and not HEX_ADDRESS.fullmatch(expected_sender))):
            item["evidence"].append("invalid transaction hash, token, recipient, or optional sender format")
            results.append(item)
            continue
        try:
            expected_amount = int(amount_raw)
            if expected_amount < 0 or str(expected_amount) != amount_raw.strip():
                raise ValueError
        except (TypeError, ValueError):
            item["evidence"].append("amount_raw must be a canonical non-negative integer string")
            results.append(item)
            continue

        try:
            receipt = call(rpc_url, "eth_getTransactionReceipt", [tx_hash])
            if receipt is None:
                item["status"] = "UNKNOWN"
                item["evidence"].append("transaction receipt not found on the selected network")
                results.append(item)
                continue
            if not isinstance(receipt, dict):
                raise RPCError("RPC returned malformed transaction receipt")
            if str(receipt.get("transactionHash", "")).lower() != tx_hash.lower():
                raise RPCError("RPC receipt transaction hash does not match request")
            if receipt.get("status") != "0x1":
                item["status"] = "FAILED_ONCHAIN"
                item["evidence"].append("transaction receipt status is not successful")
                item["block_number"] = receipt.get("blockNumber")
                results.append(item)
                continue

            block_number = _hex_int(receipt.get("blockNumber"), "receipt block number")
            receipt_block_hash = receipt.get("blockHash")
            if not isinstance(receipt_block_hash, str) or not re.fullmatch(r"0x[0-9a-fA-F]{64}", receipt_block_hash):
                raise RPCError("receipt omitted a valid block hash")

            canonical_block = call(rpc_url, "eth_getBlockByNumber", [hex(block_number), False])
            if not isinstance(canonical_block, dict) or not canonical_block.get("hash"):
                raise RPCError("RPC did not return the canonical block at receipt height")
            if str(canonical_block["hash"]).lower() != receipt_block_hash.lower():
                item["status"] = "REORG_DETECTED"
                item["block_number"] = block_number
                item["evidence"].append("receipt block hash differs from the block currently returned at that height")
                results.append(item)
                continue
            item["canonicality_checked"] = True
            item["block_number"] = block_number
            item["block_hash"] = receipt_block_hash
            item["evidence"].append("receipt block hash matches the block returned at the same height by this RPC; single-provider consistency only")

            latest_number = _hex_int(call(rpc_url, "eth_blockNumber", []), "latest block number")
            if latest_number < block_number:
                raise RPCError("RPC latest block is behind the receipt block")
            confirmations = latest_number - block_number + 1
            item["confirmations"] = confirmations

            recipient_topic = _topic_address(recipient)
            sender_topic = _topic_address(expected_sender) if expected_sender else None
            logs = receipt.get("logs")
            if not isinstance(logs, list):
                raise RPCError("RPC receipt logs field is malformed")
            matched = []
            for log in logs:
                if not isinstance(log, dict):
                    continue
                topics = log.get("topics") or []
                if (str(log.get("address", "")).lower() != token.lower()
                        or len(topics) < 3
                        or str(topics[0]).lower() != TRANSFER_TOPIC
                        or str(topics[2]).lower() != recipient_topic):
                    continue
                if sender_topic and (len(topics) < 2 or str(topics[1]).lower() != sender_topic):
                    continue
                try:
                    value = _hex_int(log.get("data"), "Transfer log amount")
                except RPCError:
                    continue
                if value == expected_amount:
                    matched.append(log)

            item["matching_transfer_logs"] = len(matched)
            if not matched:
                item["status"] = "MISMATCH_ONCHAIN"
                item["evidence"].append("no exact token/recipient/amount" + ("/sender" if expected_sender else "") + " Transfer event found")
            elif confirmations >= min_confirmations:
                item["status"] = "CONFIRMATION_THRESHOLD_MET"
                item["evidence"].append("exact ERC-20 Transfer event matched and configured block-confirmation threshold met")
            else:
                item["status"] = "PENDING_CONFIRMATIONS"
                item["evidence"].append("exact ERC-20 Transfer event matched; configured block-confirmation threshold not yet met")
        except RPCError as exc:
            item["status"] = "RPC_ERROR"
            item["evidence"].append(str(exc))
        results.append(item)

    counts = {}
    for item in results:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    return {
        "product": "AEGIS Settlement Truth Layer",
        "version": "1.1.0",
        "policy_version": "evm-erc20-confirmations-v1",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "network": _network_name(expected_chain_id),
        "chain_id": expected_chain_id,
        "verification_method": "eth_chainId + receipt + canonical block-hash consistency + latest block height + ERC-20 Transfer log",
        "min_confirmations": min_confirmations,
        "read_only": True,
        "transaction_submitted": False,
        "wallet_access": False,
        "independent_rpc_agreement": False,
        "provider_count": 1,
        "counts": counts,
        "results": results,
        "limitations": [
            "A block confirmation threshold is an operational policy, not a protocol-finality guarantee.",
            "Block-hash consistency is checked against the same RPC provider; this is not independent consensus verification.",
            "Only ERC-20 Transfer logs are evaluated; native-asset transfers, internal calls, and bridge-specific settlement are not evaluated.",
            "Optional sender matching checks the Transfer event's from topic, not the transaction fee payer or governance authority.",
            "No independent second RPC provider is queried in this release.",
            "A matching event does not prove governance authorization, payer identity, or legal entitlement.",
            "Token contract identity and chain are checked against supplied inputs, not an external token registry.",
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
    parser.add_argument("--min-confirmations", type=int, default=12,
                        help="Operational block-confirmation threshold; not a finality guarantee")
    parser.add_argument("--out", default="onchain-verification.json")
    args = parser.parse_args()
    rows = json.loads(Path(args.receipts).read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        parser.error("--receipts must contain a JSON array")
    if args.chain_id <= 0 or args.min_confirmations < 0:
        parser.error("--chain-id must be positive and --min-confirmations non-negative")
    try:
        report = verify_receipts(rows, args.rpc_url, expected_chain_id=args.chain_id,
                                 min_confirmations=args.min_confirmations)
    except RPCError as exc:
        parser.error(str(exc))
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": args.out, "counts": report["counts"], "read_only": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
