import csv
import json
import tempfile
import unittest
from pathlib import Path

from ingest import load_rows


class IngestTests(unittest.TestCase):
    def test_reads_authorization_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "auth.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=[
                    "authorization_id", "tx_hash", "chain_id", "token_address", "recipient", "amount_raw"
                ])
                writer.writeheader()
                writer.writerow({
                    "authorization_id": "A1", "tx_hash": "0xabc", "chain_id": "42161",
                    "token_address": "0xt", "recipient": "0xr", "amount_raw": "42"
                })
            rows = load_rows(path, "authorizations")
            self.assertEqual(rows[0]["amount_raw"], "42")

    def test_normalizes_csv_success_boolean(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipts.csv"
            fields = ["tx_hash", "chain_id", "token_address", "recipient", "amount_raw", "block_number", "success"]
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                writer.writerow(dict(zip(fields, ["0xa", "42161", "0xt", "0xr", "42", "99", "true"])))
            self.assertIs(load_rows(path, "receipts")[0]["success"], True)

    def test_rejects_missing_csv_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text("tx_hash,amount_raw\n0xa,1\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                load_rows(path, "authorizations")

    def test_rejects_invalid_success_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            path.write_text(
                "tx_hash,chain_id,token_address,recipient,amount_raw,block_number,success\n"
                "0xa,42161,0xt,0xr,1,1,maybe\n", encoding="utf-8"
            )
            with self.assertRaisesRegex(ValueError, "success must be true/false"):
                load_rows(path, "receipts")

    def test_reads_json_array(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "auth.json"
            path.write_text(json.dumps([{
                "authorization_id": "A1", "tx_hash": "0xabc", "chain_id": "42161",
                "token_address": "0xt", "recipient": "0xr", "amount_raw": "42"
            }]), encoding="utf-8")
            self.assertEqual(len(load_rows(path, "authorizations")), 1)


if __name__ == "__main__":
    unittest.main()
