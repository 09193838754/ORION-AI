import tempfile
import unittest
from pathlib import Path

from proofflow_release import _md_cell, markdown_report


class ProofFlowMarkdownSafetyTests(unittest.TestCase):
    def test_md_cell_escapes_table_delimiters_and_line_breaks(self):
        self.assertEqual(_md_cell("HIGH|CRITICAL\\path\nnext"), "HIGH\\|CRITICAL\\\\path next")

    def test_report_escapes_untrusted_triage_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            auth = Path(tmp) / "auth|source.csv"
            receipt = Path(tmp) / "receipt.csv"
            auth.write_text("id\n", encoding="utf-8")
            receipt.write_text("tx\n", encoding="utf-8")
            report = {
                "reconciliation_counts": {"MISMATCH": 1},
                "product": "AEGIS ProofFlow",
                "version": "1.0",
                "input_summary": {
                    "authorization_rows": 1,
                    "receipt_rows": 1,
                    "orphan_receipt_hashes": 0,
                },
                "verified_share_pct": 0,
                "triage_queue": [{
                    "priority": "HIGH|P0",
                    "status": "MISMATCH|OVERRIDE",
                    "tx_hash": "0xabc|injected",
                    "why": ["bad|field"],
                    "recommended_action": "review\nnew row",
                }],
            }
            rendered = markdown_report(report, auth, receipt)
            self.assertIn("HIGH\\|P0", rendered)
            self.assertIn("MISMATCH\\|OVERRIDE", rendered)
            self.assertIn("0xabc\\|injected", rendered)
            self.assertNotIn("|injected |", rendered)
            self.assertIn("auth\\|source.csv", rendered)
            self.assertNotIn("review\nnew row", rendered)


if __name__ == "__main__":
    unittest.main()
