import unittest
from proofflow import reconcile
from intelligence import analyze


def auth(**overrides):
    row = {
        "authorization_id": "GOV-001",
        "tx_hash": "0xabc",
        "chain_id": "42161",
        "token_address": "0xToken",
        "recipient": "0xRecipient",
        "amount_raw": "1000000",
    }
    row.update(overrides)
    return row


def receipt(**overrides):
    row = {
        "tx_hash": "0xABC",
        "chain_id": "42161",
        "token_address": "0xtoken",
        "recipient": "0xrecipient",
        "amount_raw": "1000000",
        "block_number": 123,
        "success": True,
    }
    row.update(overrides)
    return row


class ProofFlowTests(unittest.TestCase):
    def test_exact_match_is_verified_and_read_only(self):
        report = reconcile([auth()], [receipt()])
        self.assertEqual(report["counts"]["VERIFIED"], 1)
        self.assertTrue(report["read_only"])
        self.assertFalse(report["live_chain_verification"])
        self.assertEqual(len(report["results"][0]["evidence_sha256"]), 64)

    def test_amount_mismatch_is_partial(self):
        report = reconcile([auth()], [receipt(amount_raw="999")])
        self.assertEqual(report["results"][0]["status"], "PARTIAL")
        self.assertIn("amount_raw", report["results"][0]["differences"])

    def test_missing_receipt_is_unknown_not_nonpayment(self):
        report = reconcile([auth()], [])
        self.assertEqual(report["results"][0]["status"], "UNKNOWN")
        self.assertIn("not proof of non-payment", report["results"][0]["reasons"][0])

    def test_duplicate_hash_is_ambiguous(self):
        report = reconcile([auth(), auth(authorization_id="GOV-002")], [receipt()])
        self.assertEqual(report["results"][0]["status"], "AMBIGUOUS")

    def test_wrong_chain_is_partial(self):
        report = reconcile([auth()], [receipt(chain_id="1")])
        self.assertEqual(report["results"][0]["status"], "PARTIAL")

    def test_failed_receipt_is_partial(self):
        report = reconcile([auth()], [receipt(success=False)])
        self.assertEqual(report["results"][0]["status"], "PARTIAL")

    def test_each_missing_authorization_hash_is_retained(self):
        report = reconcile([auth(tx_hash=""), auth(authorization_id="GOV-002", tx_hash=None)], [])
        self.assertEqual(report["counts"]["NOT_EVALUABLE"], 2)
        self.assertEqual({x["authorization_id"] for x in report["results"]}, {"GOV-001", "GOV-002"})

    def test_missing_receipt_hash_is_added_to_human_review_queue(self):
        report = analyze([auth()], [receipt(tx_hash="")])
        self.assertEqual(report["input_summary"]["receipt_rows_missing_tx_hash"], 1)
        self.assertEqual(report["triage_queue"][0]["status"], "ORPHAN_RECEIPT_NOT_EVALUABLE")
        self.assertIsNone(report["triage_queue"][0]["tx_hash"])

    def test_missing_receipt_preserves_original_source_row_number(self):
        report = analyze([auth()], [receipt(), receipt(tx_hash="")])
        self.assertEqual(report["triage_queue"][0]["source_row_number"], 2)

    def test_missing_hash_rows_sort_with_missing_authorization_ids(self):
        report = reconcile([auth(authorization_id=None, tx_hash=""), auth(tx_hash="")], [])
        self.assertEqual(report["counts"]["NOT_EVALUABLE"], 2)


if __name__ == "__main__":
    unittest.main()
