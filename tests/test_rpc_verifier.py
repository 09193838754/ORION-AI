import unittest
from rpc_verifier import verify_receipts, RPCError, TRANSFER_TOPIC

TX = "0x" + "a" * 64
TOKEN = "0x" + "1" * 40
RECIPIENT = "0x" + "2" * 40
SENDER = "0x" + "3" * 40
TOPIC_TO = "0x" + "0" * 24 + RECIPIENT[2:]
TOPIC_FROM = "0x" + "0" * 24 + SENDER[2:]
BLOCK_HASH = "0x" + "b" * 64
_DEFAULT_RECEIPT = object()


def receipt(sender_topic=TOPIC_FROM, block_hash=BLOCK_HASH):
    return {
        "transactionHash": TX,
        "status": "0x1",
        "blockNumber": "0x10",
        "blockHash": block_hash,
        "logs": [{
            "address": TOKEN,
            "topics": [TRANSFER_TOPIC, sender_topic, TOPIC_TO],
            "data": "0xf4240",
        }],
    }


class MockRPC:
    def __init__(self, latest="0x20", canonical_hash=BLOCK_HASH, tx_receipt=_DEFAULT_RECEIPT, chain="0xa4b1"):
        self.latest = latest
        self.canonical_hash = canonical_hash
        self.tx_receipt = receipt() if tx_receipt is _DEFAULT_RECEIPT else tx_receipt
        self.chain = chain
        self.calls = []

    def __call__(self, url, method, params):
        self.calls.append((method, params))
        if method == "eth_chainId":
            return self.chain
        if method == "eth_getTransactionReceipt":
            return self.tx_receipt
        if method == "eth_getBlockByNumber":
            return {"number": params[0], "hash": self.canonical_hash}
        if method == "eth_blockNumber":
            return self.latest
        raise AssertionError("Unexpected RPC method: " + method)


class RPCVerifierTests(unittest.TestCase):
    def row(self, **overrides):
        row = {"tx_hash": TX, "token_address": TOKEN, "recipient": RECIPIENT, "amount_raw": "1000000"}
        row.update(overrides)
        return row

    def test_exact_transfer_meets_confirmation_threshold(self):
        rpc = MockRPC()
        report = verify_receipts([self.row()], "https://rpc.example", rpc)
        self.assertEqual(report["counts"]["CONFIRMATION_THRESHOLD_MET"], 1)
        result = report["results"][0]
        self.assertTrue(result["canonicality_checked"])
        self.assertEqual(result["confirmations"], 17)
        self.assertTrue(report["read_only"])
        self.assertFalse(report["transaction_submitted"])

    def test_pending_when_threshold_not_met(self):
        rpc = MockRPC(latest="0x12")
        report = verify_receipts([self.row()], "https://rpc.example", rpc, min_confirmations=12)
        self.assertEqual(report["counts"]["PENDING_CONFIRMATIONS"], 1)
        self.assertEqual(report["results"][0]["confirmations"], 3)

    def test_reorg_or_block_hash_change_is_detected(self):
        rpc = MockRPC(canonical_hash="0x" + "c" * 64)
        report = verify_receipts([self.row()], "https://rpc.example", rpc)
        self.assertEqual(report["counts"]["REORG_DETECTED"], 1)
        self.assertFalse(report["results"][0]["canonicality_checked"])

    def test_wrong_amount_is_mismatch(self):
        report = verify_receipts([self.row(amount_raw="7")], "https://rpc.example", MockRPC())
        self.assertEqual(report["counts"]["MISMATCH_ONCHAIN"], 1)

    def test_expected_sender_is_checked(self):
        report = verify_receipts([self.row(sender="0x" + "4" * 40)], "https://rpc.example", MockRPC())
        self.assertEqual(report["counts"]["MISMATCH_ONCHAIN"], 1)

    def test_expected_sender_match_is_accepted(self):
        report = verify_receipts([self.row(sender=SENDER)], "https://rpc.example", MockRPC())
        self.assertEqual(report["counts"]["CONFIRMATION_THRESHOLD_MET"], 1)

    def test_wrong_chain_is_rejected(self):
        with self.assertRaises(RPCError):
            verify_receipts([], "https://rpc.example", MockRPC(chain="0x1"))

    def test_configured_evm_chain_is_supported(self):
        rpc = MockRPC(chain="0x89")
        report = verify_receipts([self.row()], "https://polygon-rpc.example", rpc, expected_chain_id=137)
        self.assertEqual(report["chain_id"], 137)
        self.assertEqual(report["network"], "EVM chain 137")
        self.assertEqual(report["counts"]["CONFIRMATION_THRESHOLD_MET"], 1)

    def test_bad_hash_is_not_evaluable_without_receipt_lookup(self):
        rpc = MockRPC()
        report = verify_receipts([self.row(tx_hash="bad")], "https://rpc.example", rpc)
        self.assertEqual(report["counts"]["NOT_EVALUABLE"], 1)
        self.assertNotIn("eth_getTransactionReceipt", [call[0] for call in rpc.calls])

    def test_missing_receipt_is_unknown(self):
        rpc = MockRPC(tx_receipt=None)
        report = verify_receipts([self.row()], "https://rpc.example", rpc)
        self.assertEqual(report["counts"]["UNKNOWN"], 1)

    def test_failed_transaction_is_not_counted_as_payment(self):
        failed = receipt()
        failed["status"] = "0x0"
        report = verify_receipts([self.row()], "https://rpc.example", MockRPC(tx_receipt=failed))
        self.assertEqual(report["counts"]["FAILED_ONCHAIN"], 1)

    def test_missing_block_hash_is_rpc_error(self):
        malformed = receipt()
        malformed.pop("blockHash")
        report = verify_receipts([self.row()], "https://rpc.example", MockRPC(tx_receipt=malformed))
        self.assertEqual(report["counts"]["RPC_ERROR"], 1)

    def test_invalid_confirmation_policy_is_rejected(self):
        with self.assertRaises(ValueError):
            verify_receipts([], "https://rpc.example", MockRPC(), min_confirmations=-1)


if __name__ == "__main__":
    unittest.main()
