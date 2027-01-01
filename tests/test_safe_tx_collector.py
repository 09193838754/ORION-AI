import unittest

from safe_tx_collector import (
    BASE_URL,
    SafeServiceError,
    _safe_next_url,
    collect_safe_transactions,
)

SAFE = "0x0efccb b9e2c09ea29551879bd9da32362b32fc89".replace(" ", "")


class SafeCollectorTests(unittest.TestCase):
    def test_collects_and_preserves_raw_records(self):
        calls = []
        pages = [
            {
                "count": 2,
                "next": "https://api.safe.global/tx-service/arb1/api/v2/safes/" + SAFE.lower() + "/all-transactions/?limit=100&offset=1",
                "results": [{"tx_type": "MULTISIG_TRANSACTION", "transactionHash": "0xabc"}],
            },
            {"count": 2, "next": None,
             "results": [{"tx_type": "ETHEREUM_TRANSACTION", "transactionHash": "0xabc"}]},
        ]

        def fake_fetch(url):
            calls.append(url)
            return pages[len(calls) - 1]

        result = collect_safe_transactions(SAFE, fetch=fake_fetch)
        self.assertEqual(len(calls), 2)
        self.assertEqual(result["source"]["chain_id"], 42161)
        self.assertEqual(result["raw_record_count"], 2)
        self.assertEqual(result["deduplicated_record_count"], 2)
        self.assertTrue(result["read_only"])
        self.assertFalse(result["transaction_submitted"])

    def test_rejects_bad_address(self):
        with self.assertRaises(ValueError):
            collect_safe_transactions("0x1234", fetch=lambda _: {})

    def test_rejects_non_official_base(self):
        with self.assertRaises(SafeServiceError):
            collect_safe_transactions(SAFE, base_url="https://example.com/tx-service/arb1", fetch=lambda _: {})

    def test_rejects_pagination_escape(self):
        with self.assertRaises(SafeServiceError):
            _safe_next_url(
                BASE_URL + "/api/v2/safes/" + SAFE + "/all-transactions/",
                "https://evil.example/steal",
                BASE_URL,
            )

    def test_rejects_bad_response_shape(self):
        with self.assertRaises(SafeServiceError):
            collect_safe_transactions(SAFE, fetch=lambda _: {"count": 0, "results": {}})

    def test_counts_distinct_transfer_ids_with_same_transaction_hash(self):
        tx_hash = "0x" + "a" * 64
        common = {"tx_type": "ETHEREUM_TRANSACTION", "transactionHash": tx_hash}
        pages = [{
            "count": 1,
            "next": None,
            "results": [
                {**common, "transferId": "transfer-1", "value": "10"},
                {**common, "transferId": "transfer-2", "value": "20"},
                {**common, "transferId": "transfer-1", "value": "10"},
            ],
        }]

        result = collect_safe_transactions(
            SAFE,
            fetch=lambda _: pages[0],
        )
        self.assertEqual(result["raw_record_count"], 3)
        self.assertEqual(result["deduplicated_record_count"], 2)
        self.assertEqual(len(result["records"]), 3)
        self.assertEqual(result["records"][0]["tx_type"], "ETHEREUM_TRANSACTION")

    def test_bounds_pages(self):
        with self.assertRaises(ValueError):
            collect_safe_transactions(SAFE, max_pages=11, fetch=lambda _: {})


if __name__ == "__main__":
    unittest.main()
