import tempfile
import unittest
from pathlib import Path
from proofflow_release import markdown_report, sha256_file
from intelligence import analyze

class ReleasePackageTests(unittest.TestCase):
    def test_markdown_report_discloses_limits_and_exceptions(self):
        auth = [{"authorization_id":"A1","tx_hash":"0xabc","chain_id":"42161","token_address":"0xt","recipient":"0xr","amount_raw":"10"}]
        report = analyze(auth, [])
        with tempfile.TemporaryDirectory() as tmp:
            a, r = Path(tmp)/"auth.csv", Path(tmp)/"receipts.csv"
            a.write_text("sample", encoding="utf-8")
            r.write_text("sample2", encoding="utf-8")
            rendered = markdown_report(report, a, r)
        self.assertIn("Live-chain verification: No", rendered)
        self.assertIn("UNKNOWN", rendered)
        self.assertIn("not proof of non-payment", rendered)

    def test_sha256_is_stable(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/"input.txt"
            p.write_text("aegis", encoding="utf-8")
            self.assertEqual(sha256_file(p), sha256_file(p))

if __name__ == "__main__":
    unittest.main()
