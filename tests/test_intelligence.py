import unittest

from intelligence import analyze


class IntelligenceTests(unittest.TestCase):
    def setUp(self):
        self.auth = [{
            "authorization_id": "A-1", "tx_hash": "0xabc",
            "chain_id": "42161", "token_address": "0xtoken",
            "recipient": "0xrecipient", "amount_raw": "100",
        }]
        self.receipt = [{
            "tx_hash": "0xabc", "chain_id": "42161",
            "token_address": "0xtoken", "recipient": "0xrecipient",
            "amount_raw": "100", "block_number": 123, "success": True,
        }]

    def test_exact_match_has_no_queue_item(self):
        result = analyze(self.auth, self.receipt)
        self.assertEqual(result["reconciliation_counts"]["VERIFIED"], 1)
        self.assertEqual(result["triage_queue"], [])
        self.assertEqual(result["verified_share_pct"], 100.0)

    def test_orphan_receipt_is_flagged(self):
        orphan = dict(self.receipt[0], tx_hash="0xorphan")
        result = analyze(self.auth, self.receipt + [orphan])
        self.assertEqual(result["input_summary"]["orphan_receipt_hashes"], 1)
        self.assertEqual(result["triage_queue"][0]["status"], "ORPHAN_RECEIPT")

    def test_missing_receipt_is_review_item(self):
        result = analyze(self.auth, [])
        self.assertEqual(result["triage_queue"][0]["status"], "UNKNOWN")
        self.assertIn("independently verify", result["triage_queue"][0]["recommended_action"])

    def test_mismatch_is_prioritized(self):
        bad = dict(self.receipt[0], amount_raw="999")
        result = analyze(self.auth, [bad])
        self.assertEqual(result["triage_queue"][0]["status"], "PARTIAL")
        self.assertEqual(result["triage_queue"][0]["priority"], "HIGH")

    def test_empty_input_has_no_fake_percentage(self):
        result = analyze([], [])
        self.assertIsNone(result["verified_share_pct"])
        self.assertEqual(result["triage_queue"], [])

    def test_scores_are_not_claimed_as_probabilities(self):
        result = analyze(self.auth, [])
        self.assertTrue(any("not probabilities" in note for note in result["decision_notes"]))


if __name__ == "__main__":
    unittest.main()
