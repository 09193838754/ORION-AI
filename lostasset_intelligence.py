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



MAX_SCAN_BLOCK_SPAN = 2000
MAX_SCAN_TOKENS = 10


def discover_contract_receipts(rpc_url: str, chain_id: int, from_block: int,
                               to_block: int, token_addresses: list[str]) -> dict:
    """Find ERC-20 transfers to contract addresses in a bounded block window.

    These are investigation leads only: contracts commonly custody legitimate
    assets, so this function never labels funds lost, abandoned, or claimable.
    """
    if not rpc_url.startswith("https://"):
        raise CandidateError("RPC endpoint must use HTTPS")
    if chain_id <= 0 or from_block < 0 or to_block < from_block:
        raise CandidateError("invalid chain or block range")
    if to_block - from_block + 1 > MAX_SCAN_BLOCK_SPAN:
        raise CandidateError(f"block range exceeds {MAX_SCAN_BLOCK_SPAN} blocks")
    if not token_addresses or len(token_addresses) > MAX_SCAN_TOKENS:
        raise CandidateError(f"provide 1 to {MAX_SCAN_TOKENS} token addresses")
    if any(not ADDRESS.fullmatch(str(a)) for a in token_addresses):
        raise CandidateError("every token address must be a 20-byte hex address")

    observed_chain = int(rpc_call(rpc_url, "eth_chainId", []), 16)
    if observed_chain != chain_id:
        raise CandidateError(f"chain ID mismatch: expected {chain_id}, observed {observed_chain}")

    raw_logs = []
    for token in token_addresses:
        logs = rpc_call(rpc_url, "eth_getLogs", [{
            "fromBlock": hex(from_block),
            "toBlock": hex(to_block),
            "address": token,
            "topics": [TRANSFER_TOPIC]
        }])
        raw_logs.extend((token, log) for log in logs or [])

    leads = []
    seen = set()
    for token, log in raw_logs:
        # Treat RPC log payloads as untrusted; independently verify the filter result.
        if not isinstance(log, dict) or str(log.get("address", "")).lower() != token.lower():
            continue
        topics = log.get("topics") or []
        if (len(topics) < 3
                or str(topics[0]).lower() != TRANSFER_TOPIC
                or not HEX32.fullmatch(str(topics[1]))
                or not HEX32.fullmatch(str(topics[2]))):
            continue
        tx_hash = str(log.get("transactionHash", ""))
        log_index = str(log.get("logIndex", ""))
        block_number = str(log.get("blockNumber", ""))
        amount_data = str(log.get("data", ""))
        if (not HEX32.fullmatch(tx_hash)
                or not re.fullmatch(r"0x[0-9a-fA-F]+", log_index)
                or not re.fullmatch(r"0x[0-9a-fA-F]+", block_number)
                or not re.fullmatch(r"0x[0-9a-fA-F]{64}", amount_data)):
            continue
        recipient_topic = str(topics[2])
        recipient = "0x" + recipient_topic[-40:]
        if recipient.lower() == "0x" + "0" * 40:
            continue
        key = (tx_hash.lower(), log_index.lower())
        if key in seen:
            continue
        seen.add(key)
        code = rpc_call(rpc_url, "eth_getCode", [recipient, block_number])
        if isinstance(code, str) and code.startswith("0x") and code != "0x":
            leads.append({
                "status": "CONTRACT_RECIPIENT_REVIEW_LEAD",
                "token_address": token,
                "recipient_contract": recipient,
                "tx_hash": tx_hash,
                "block_number": int(block_number, 16),
                "amount_raw": str(int(amount_data, 16)),
                "evidence": "ERC20 Transfer event to an address with contract bytecode at the event block",
                "ownership_proven": False,
                "recoverability_proven": False,
                "company_entitlement_proven": False,
                "interpretation": "Contract custody is common and is not evidence of lost or abandoned funds."
            })
    return {
        "chain_id": chain_id,
        "from_block": from_block,
        "to_block": to_block,
        "token_contracts_scanned": len(token_addresses),
        "transfer_logs_examined": len(raw_logs),
        "candidate_leads": leads,
        "limitations": [
            "Bounded scan of only the explicitly supplied token contracts and block range.",
            "A contract recipient is not necessarily a stuck or lost asset.",
            "No ownership, abandonment, recoverability, or company entitlement is inferred.",
            "RPC data is from one configured provider and is not independently consensus-verified."
        ]
    }



MAX_CONFIGURED_NETWORKS = 5



def validate_token_registry(config: dict) -> dict:
    """Validate an operator-maintained, chain-specific token provenance manifest."""
    entries = config.get("token_registry")
    if not isinstance(entries, list) or not entries:
        raise CandidateError("network config requires a non-empty token_registry array")
    registry = {}
    for entry in entries:
        if not isinstance(entry, dict):
            raise CandidateError("token_registry entries must be objects")
        try:
            chain_id = int(entry["chain_id"])
            address = str(entry["address"])
            symbol = str(entry["symbol"]).strip()
            decimals = int(entry["decimals"])
            source_url = str(entry["source_url"])
            checked_on = str(entry["checked_on"])
            approved = entry["approved"]
            source_sha256 = str(entry["source_sha256"])
        except (KeyError, TypeError, ValueError):
            raise CandidateError("registry entry requires chain_id, address, symbol, decimals, source_url, checked_on, approved and source_sha256") from None
        if chain_id <= 0 or not ADDRESS.fullmatch(address):
            raise CandidateError("registry chain_id or token address is invalid")
        if not symbol or len(symbol) > 32 or decimals < 0 or decimals > 36:
            raise CandidateError("registry symbol or decimals are invalid")
        if not source_url.startswith("https://") or not re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}", checked_on):
            raise CandidateError("registry source_url must be HTTPS and checked_on must be YYYY-MM-DD")
        if approved is not True:
            raise CandidateError("every scanned token must be explicitly approved after human verification")
        if not re.fullmatch(r"[0-9a-fA-F]{64}", source_sha256):
            raise CandidateError("registry source_sha256 must be a 32-byte SHA-256 hex digest")
        key = (chain_id, address.lower())
        if key in registry:
            raise CandidateError("duplicate chain-specific token in token_registry")
        registry[key] = {
            "symbol": symbol,
            "decimals": decimals,
            "source_url": source_url,
            "checked_on": checked_on,
            "approved": approved,
            "source_sha256": source_sha256.lower(),
        }
    return registry


def scan_network_config(config: dict) -> dict:
    """Run bounded, read-only discovery for a small operator-defined EVM network set."""
    if not isinstance(config, dict) or not isinstance(config.get("networks"), list):
        raise CandidateError("network config must be an object with a networks array")
    networks = config["networks"]
    if not networks or len(networks) > MAX_CONFIGURED_NETWORKS:
        raise CandidateError(f"configure 1 to {MAX_CONFIGURED_NETWORKS} networks")
    registry = validate_token_registry(config)
    results = []
    seen_chain_ids = set()
    for item in networks:
        if not isinstance(item, dict):
            raise CandidateError("each network entry must be an object")
        try:
            chain_id = int(item["chain_id"])
            from_block = int(item["from_block"])
            to_block = int(item["to_block"])
            rpc_url = str(item["rpc_url"])
            tokens = item["token_addresses"]
        except (KeyError, TypeError, ValueError):
            raise CandidateError("network entry requires chain_id, rpc_url, from_block, to_block and token_addresses") from None
        if chain_id in seen_chain_ids:
            raise CandidateError("duplicate chain_id in network config")
        seen_chain_ids.add(chain_id)
        if not isinstance(tokens, list):
            raise CandidateError("token_addresses must be an array")
        if any((chain_id, str(token).lower()) not in registry for token in tokens):
            results.append({
                "chain_id": chain_id,
                "status": "SCAN_BLOCKED_UNREGISTERED_TOKEN",
                "reason": "Every scanned token must have a chain-specific token_registry entry.",
                "candidate_leads": [],
                "ownership_proven": False,
                "company_entitlement_proven": False,
            })
            continue
        token_metadata = [
            {"address": token, **registry[(chain_id, str(token).lower())]}
            for token in tokens
        ]
        # Never include RPC URLs in reports; providers may use private credentials in endpoint paths.
        try:
            result = discover_contract_receipts(rpc_url, chain_id, from_block, to_block, tokens)
            results.append({"chain_id": chain_id, "status": "SCAN_COMPLETED", "token_registry": token_metadata, **result})
        except (CandidateError, RuntimeError, OSError, ValueError) as exc:
            results.append({
                "chain_id": chain_id,
                "status": "SCAN_ERROR",
                "reason": str(exc),
                "candidate_leads": [],
                "ownership_proven": False,
                "company_entitlement_proven": False,
            })
    return {
        "product": "AEGIS Lost Asset Intelligence",
        "mode": "READ_ONLY_MULTI_NETWORK_BOUNDED_DISCOVERY",
        "network_count": len(results),
        "network_results": results,
        "limitations": [
            "Each network uses an operator-supplied HTTPS RPC endpoint and chain-specific tokens listed in an operator-maintained provenance registry.",
            "Registry provenance URLs and dates are operator-supplied metadata; this tool does not independently certify token authenticity.",
            "Each network scan is independently limited to 2,000 blocks and 10 token contracts.",
            "This is not a full-chain or all-token indexer; native assets, internal calls and bridges are excluded.",
            "RPC data is not independently consensus-verified.",
            "Contract recipients are investigation leads only, not proof of lost, abandoned, recoverable, owned, or company-entitled assets.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="JSON array of operator-supplied candidate transfers")
    parser.add_argument("--network-config", help="JSON config for up to 5 bounded EVM network scans")
    parser.add_argument("--scan-from-block", type=int, help="Start block for bounded contract-recipient discovery")
    parser.add_argument("--scan-to-block", type=int, help="End block for bounded contract-recipient discovery")
    parser.add_argument("--chain-id", type=int, help="Expected EVM chain ID for discovery mode")
    parser.add_argument("--token-address", action="append", default=[], help="ERC-20 contract to scan; repeat up to 10 times")
    parser.add_argument("--rpc-url", help="HTTPS read-only EVM JSON-RPC endpoint (single-network modes)")
    parser.add_argument("--min-confirmations", type=int, default=12)
    parser.add_argument("--out", default="lostasset-report.json")
    args = parser.parse_args()
    if args.min_confirmations < 1:
        parser.error("--min-confirmations must be at least 1")
    try:
        if args.network_config:
            if args.input or args.scan_from_block is not None or args.scan_to_block is not None:
                parser.error("--network-config cannot be combined with --input or single-network discovery flags")
            config = json.loads(Path(args.network_config).read_text(encoding="utf-8"))
            payload = scan_network_config(config)
            Path(args.out).write_text(json.dumps(payload, indent=2), encoding="utf-8")
            total = sum(len(item.get("candidate_leads", [])) for item in payload["network_results"])
            print(json.dumps({"out": args.out, "network_count": payload["network_count"], "candidate_count": total}, indent=2))
            return 0 if all(item["status"] == "SCAN_COMPLETED" for item in payload["network_results"]) else 1
        if not args.rpc_url:
            parser.error("single-network mode requires --rpc-url")
        if args.scan_from_block is not None or args.scan_to_block is not None:
            if args.scan_from_block is None or args.scan_to_block is None or args.chain_id is None:
                parser.error("discovery mode requires --chain-id, --scan-from-block and --scan-to-block")
            payload = {"product": "AEGIS Lost Asset Intelligence", "mode": "READ_ONLY_BOUNDED_DISCOVERY", **discover_contract_receipts(args.rpc_url, args.chain_id, args.scan_from_block, args.scan_to_block, args.token_address)}
            Path(args.out).write_text(json.dumps(payload, indent=2), encoding="utf-8")
            print(json.dumps({"out": args.out, "candidate_count": len(payload["candidate_leads"])}, indent=2))
            return 0
        if not args.input:
            parser.error("provide --input or bounded discovery arguments")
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
