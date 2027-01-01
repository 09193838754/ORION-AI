"""Synthetic end-to-end tests for Safe normalization -> dual RPC receipt checks.

All fixtures are fabricated and deterministic. No network calls are made.
"""
import unittest

from rpc_verifier import TRANSFER_TOPIC
from safe_rpc_bridge import verify_safe_snapshot

SAFE = "0x" + "1" * 40
TX = "0x" + "a" * 64
TOKEN = "0x" + "2" * 40
SENDER = "0x" + "3" * 40
RECIPIENT = "0x" + "4" * 40
BLOCK_HASH = "0x" + "b" * 64
BLOCK_NUMBER = 100
LATEST_BLOCK = 120
AMOUNT = 1_000_000


def topic_address(address):
    return "0x" + address[2:].lower().rjust(64, "0")


def fixture_snapshot():
    # Mirrors the documented flat Safe v2 ETHEREUM_TRANSACTION shape.
    row = {
        "tx_type": "ETHEREUM_TRANSACTION",
        "type": "ERC20",
        "transactionHash": TX,
        "tokenAddress": TOKEN,
        "from": SENDER,
        "to": RECIPIENT,
        "value": str(AMOUNT),
        "transferId": "e" + TX + "0",
        "blockNumber": BLOCK_NUMBER,
    }
    return {
        "source": {
            "provider": "Safe Transaction Service",
            "chain_id": 42161,
            "network": "Arbitrum One",
        },
        "safe_address": SAFE,
        "records": [row],
    }


def fixture_authorizations():
    return [{
        "authorization_id": "SYNTHETIC-AUTH-1",
        "tx_hash": TX,
        "chain_id": "42161",
        "token_address": TOKEN,
        "recipient": RECIPIENT,
        "amount_raw": str(AMOUNT),
        "sender": SENDER,
    }]


def rpc_fixture(*, amount=AMOUNT, block_hash=BLOCK_HASH, status="0x1", latest=LATEST_BLOCK):
    receipt = {
        "transactionHash": TX,
        "status": status,
        "blockNumber": hex(BLOCK_NUMBER),
        "blockHash": block_hash,
        "logs": [{
            "address": TOKEN,
            "topics": [
                TRANSFER_TOPIC,
                topic_address(SENDER),
                topic_address(RECIPIENT),
            ],
            "data": hex(amount),
        }],
    }

    def call(_url, method, _params):
        if method == "eth_chainId":
            return hex(42161)
        if method == "eth_getTransactionReceipt":
            return receipt
        if method == "eth_getBlockByNumber":
            return {"hash": block_hash}
        if method == "eth_blockNumber":
            return hex(latest)
        raise AssertionError("Unexpected RPC method: " + method)

    return call


class SafeToDualRPCIntegrationTests(unittest.TestCase):
    def run_pipeline(self, primary_call, secondary_call, min_confirmations=12):
        return verify_safe_snapshot(
            fixture_snapshot(),
            fixture_authorizations(),
            "https://rpc-primary.example",
            "https://rpc-secondary.example",
            primary_call=primary_call,
            secondary_call=secondary_call,
            min_confirmations=min_confirmations,
        )

    def test_matching_safe_authorization_and_two_rpc_receipts_confirm(self):
        report = self.run_pipeline(rpc_fixture(), rpc_fixture())
        self.assertEqual(report["normalization"]["summary"]["claims_ready"], 1)
        self.assertEqual(
            report["dual_rpc"]["results"][0]["status"],
            "DUAL_PROVIDER_CONFIRMED",
        )
        self.assertTrue(report["read_only"])
        self.assertFalse(report["dual_rpc"]["transaction_submitted"])

    def test_rpc_transfer_disagreement_is_not_confirmed(self):
        report = self.run_pipeline(rpc_fixture(), rpc_fixture(amount=AMOUNT + 1))
        self.assertEqual(
            report["dual_rpc"]["results"][0]["status"],
            "PROVIDER_DISAGREEMENT",
        )

    def test_block_hash_disagreement_is_not_confirmed(self):
        other_hash = "0x" + "c" * 64
        report = self.run_pipeline(
            rpc_fixture(),
            rpc_fixture(block_hash=other_hash),
        )
        self.assertNotEqual(
            report["dual_rpc"]["results"][0]["status"],
            "DUAL_PROVIDER_CONFIRMED",
        )

    def test_insufficient_confirmations_remain_pending(self):
        report = self.run_pipeline(
            rpc_fixture(latest=BLOCK_NUMBER + 2),
            rpc_fixture(latest=BLOCK_NUMBER + 2),
        )
        self.assertEqual(
            report["dual_rpc"]["results"][0]["status"],
            "PENDING_CONFIRMATIONS",
        )

    def test_reverted_receipt_is_not_confirmed(self):
        report = self.run_pipeline(
            rpc_fixture(status="0x0"),
            rpc_fixture(status="0x0"),
        )
        self.assertNotEqual(
            report["dual_rpc"]["results"][0]["status"],
            "DUAL_PROVIDER_CONFIRMED",
        )

    def test_wrong_chain_is_rejected_by_rpc_verifier(self):
        def wrong_chain(_url, method, _params):
            if method == "eth_chainId":
                return "0x1"
            raise AssertionError("chain mismatch must stop further RPC calls")

        report = self.run_pipeline(wrong_chain, wrong_chain)
        self.assertNotEqual(
            report["dual_rpc"]["results"][0]["status"],
            "DUAL_PROVIDER_CONFIRMED",
        )


if __name__ == "__main__":
    unittest.main()
