import json
import tempfile
import unittest
from pathlib import Path
from ingest import load_rows

class JsonBooleanIngestTests(unittest.TestCase):
    def test_receipt_success_accepts_json_boolean_and_string(self):
        rows = [
            {"tx_hash":"0x1","chain_id":"42161","token_address":"0xt","recipient":"0xr","amount_raw":"1","block_number":1,"success":True},
            {"tx_hash":"0x2","chain_id":"42161","token_address":"0xt","recipient":"0xr","amount_raw":"1","block_number":2,"success":"true"},
            {"tx_hash":"0x3","chain_id":"42161","token_address":"0xt","recipient":"0xr","amount_raw":"1","block_number":3,"success":0},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipts.json"
            path.write_text(json.dumps(rows), encoding="utf-8")
            loaded = load_rows(path, "receipts")
        self.assertEqual([row["success"] for row in loaded], [True, True, False])

    def test_receipt_success_rejects_ambiguous_value(self):
        row = {"tx_hash":"0x1","chain_id":"42161","token_address":"0xt","recipient":"0xr","amount_raw":"1","block_number":1,"success":"maybe"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "receipts.json"
            path.write_text(json.dumps([row]), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_rows(path, "receipts")

if __name__ == "__main__":
    unittest.main()
