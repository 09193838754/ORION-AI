import unittest
from rpc_dual_verifier import verify_receipts_dual
from rpc_verifier import TRANSFER_TOPIC

TX = "0x" + "a" * 64
TOKEN = "0x" + "1" * 40
RECIPIENT = "0x" + "2" * 40
SENDER = "0x" + "3" * 40
TOPIC_TO = "0x" + "0" * 24 + RECIPIENT[2:]
TOPIC_FROM = "0x" + "0" * 24 + SENDER[2:]
BLOCK_HASH = "0x" + "b" * 64


def make_receipt(block_hash=BLOCK_HASH):
    return {
        "transactionHash": TX, "status": "0x1", "blockNumber": "0x10",
        "blockHash": block_hash,
        "logs": [{
            "address": TOKEN,
            "topics": [TRANSFER_TOPIC, TOPIC_FROM, TOPIC_TO],
            "data": "0xf4240",
        }],
    }


class FakeRPC:
    def __init__(self, block_hash=BLOCK_HASH, latest="0x20"):
        self.block_hash, self.latest = block_hash, latest

    def __call__(self, url, method, params):
        if method == "eth_chainId":
            return "0xa4b1"
        if method == "eth_getTransactionReceipt":
            return make_receipt(self.block_hash)
        if method == "eth_getBlockByNumber":
            return {"hash": self.block_hash}
        if method == "eth_blockNumber":
            return self.latest
        raise AssertionError(method)


class DualRPCTests(unittest.TestCase):
    def row(self):
        return {
            "tx_hash": TX, "token_address": TOKEN,
            "recipient": RECIPIENT, "amount_raw": "1000000",
        }

    def test_two_matching_endpoints_confirm_without_claiming_independence(self):
        report = verify_receipts_dual(
            [self.row()], "https://rpc-a.example", "https://rpc-b.example",
            FakeRPC(), FakeRPC(),
        )
        self.assertEqual(report["counts"]["DUAL_ENDPOINT_CONFIRMED"], 1)
        self.assertTrue(report["two_endpoint_agreement"])
        self.assertFalse(report["independent_rpc_agreement"])
        self.assertTrue(report["read_only"])
        self.assertFalse(report["transaction_submitted"])

    def test_different_block_hash_is_disagreement(self):
        report = verify_receipts_dual(
            [self.row()], "https://rpc-a.example", "https://rpc-b.example",
            FakeRPC(), FakeRPC("0x" + "c" * 64),
        )
        self.assertEqual(report["counts"]["PROVIDER_DISAGREEMENT"], 1)

    def test_same_url_is_rejected(self):
        with self.assertRaises(ValueError):
            verify_receipts_dual(
                [self.row()], "https://same.example", "https://same.example",
                FakeRPC(), FakeRPC(),
            )

    def test_second_endpoint_below_threshold_does_not_confirm(self):
        report = verify_receipts_dual(
            [self.row()], "https://rpc-a.example", "https://rpc-b.example",
            FakeRPC(), FakeRPC(latest="0x12"),
        )
        self.assertEqual(report["counts"]["PROVIDER_DISAGREEMENT"], 1)

    def test_endpoint_api_keys_are_not_written_to_report(self):
        primary = "https://rpc.example/v2/SECRET_PATH?api_key=SECRET_QUERY"
        report = verify_receipts_dual(
            [self.row()], primary, "https://second.example",
            FakeRPC(), FakeRPC(),
        )
        rendered = str(report)
        self.assertNotIn("SECRET_PATH", rendered)
        self.assertNotIn("SECRET_QUERY", rendered)
        self.assertNotIn("api_key", rendered)


if __name__ == "__main__":
    unittest.main()
