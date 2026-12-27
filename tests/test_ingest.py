import csv
import json
import tempfile
import unittest
from pathlib import Path

from ingest import MAX_INPUT_BYTES, load_rows


AUTH_FIELDS = ["authorization_id", "tx_hash", "chain_id", "token_address", "recipient", "amount_raw"]
RECEIPT_FIELDS = ["tx_hash", "chain_id", "token_address", "recipient", "amount_raw", "block_number", "success"]


class IngestTests(unittest.TestCase):
    def _write(self, directory, name, content):
        path = Path(directory) / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_reads_authorization_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "auth.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=AUTH_FIELDS)
                writer.writeheader()
                writer.writerow(dict(zip(AUTH_FIELDS, ["A1", "0xabc", "42161", "0xt", "0xr", "42"])))
            rows = load_rows(path, "authorizations")
            self.assertEqual(rows[0]["amount_raw"], "42")

    def test_normalizes_csv_success_boolean(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipts.csv"
            with path.open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=RECEIPT_FIELDS)
                writer.writeheader()
                writer.writerow(dict(zip(RECEIPT_FIELDS, ["0xa", "42161", "0xt", "0xr", "42", "99", "true"])))
            self.assertIs(load_rows(path, "receipts")[0]["success"], True)

    def test_rejects_missing_csv_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "bad.csv", "tx_hash,amount_raw\n0xa,1\n")
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                load_rows(path, "authorizations")

    def test_rejects_invalid_success_value(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(
                tmp, "bad.csv",
                "tx_hash,chain_id,token_address,recipient,amount_raw,block_number,success\n"
                "0xa,42161,0xt,0xr,1,1,maybe\n"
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

    def test_rejects_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "empty.json", "")
            with self.assertRaisesRegex(ValueError, "file is empty"):
                load_rows(path, "authorizations")

    def test_rejects_malformed_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "bad.json", '[{"authorization_id":]')
            with self.assertRaisesRegex(ValueError, "malformed"):
                load_rows(path, "authorizations")

    def test_rejects_duplicate_json_object_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(
                tmp, "duplicate-key.json",
                '[{"authorization_id":"A1","authorization_id":"A2","tx_hash":"","chain_id":"42161",'
                '"token_address":"0xt","recipient":"0xr","amount_raw":"1"}]'
            )
            with self.assertRaisesRegex(ValueError, "duplicate JSON object key"):
                load_rows(path, "authorizations")

    def test_rejects_csv_row_with_extra_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(
                tmp, "extra-values.csv",
                "authorization_id,tx_hash,chain_id,token_address,recipient,amount_raw\\n"
                "A1,0xabc,42161,0xt,0xr,42,unexpected\\n"
            )
            with self.assertRaisesRegex(ValueError, "more CSV values than header columns"):
                load_rows(path, "authorizations")

    def test_rejects_duplicate_csv_headers(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(
                tmp, "duplicate-header.csv",
                "authorization_id,tx_hash,chain_id,token_address,recipient,amount_raw,tx_hash\n"
            )
            with self.assertRaisesRegex(ValueError, "duplicate column headers"):
                load_rows(path, "authorizations")

    def test_rejects_exact_duplicate_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            row = {
                "authorization_id": "A1", "tx_hash": "0xabc", "chain_id": "42161",
                "token_address": "0xt", "recipient": "0xr", "amount_raw": "42"
            }
            path = self._write(tmp, "duplicate.json", json.dumps([row, row]))
            with self.assertRaisesRegex(ValueError, "duplicates an earlier row"):
                load_rows(path, "authorizations")

    def test_rejects_oversized_file_before_reading(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "large.json"
            with path.open("wb") as stream:
                stream.truncate(MAX_INPUT_BYTES + 1)
            with self.assertRaisesRegex(ValueError, "exceeds maximum size"):
                load_rows(path, "authorizations")

    def test_rejects_inconsistent_json_row_shape(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "inconsistent.json", '[{"authorization_id":"A1","tx_hash":""}]')
            with self.assertRaisesRegex(ValueError, "missing fields"):
                load_rows(path, "authorizations")

    def test_empty_json_array_is_a_valid_empty_dataset(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "no-receipts.json", "[]")
            self.assertEqual(load_rows(path, "receipts"), [])


if __name__ == "__main__":
    unittest.main()
