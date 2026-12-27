import hashlib
import json
import unittest
from unittest.mock import patch

from token_registry_import import RegistryImportError, import_token_list

TOKEN = "0x" + "a" * 40


class TokenRegistryImportTests(unittest.TestCase):
    @patch("token_registry_import.urlopen")
    def test_imported_entries_are_unapproved_and_have_digest(self, mocked):
        raw = json.dumps({"tokens": [
            {"chainId": 42161, "address": TOKEN, "symbol": "TEST", "decimals": 6},
            {"chainId": 137, "address": "0x" + "b" * 40, "symbol": "OTHER", "decimals": 18},
        ]}).encode()
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = response
        response.geturl.return_value = "https://tokens.example/list.json"
        response.read.return_value = raw
        mocked.return_value = response
        result = import_token_list("https://tokens.example/list.json", 42161)
        self.assertEqual(result["candidate_count"], 1)
        entry = result["token_registry"][0]
        self.assertFalse(entry["approved"])
        self.assertEqual(entry["review_status"], "PENDING_HUMAN_VERIFICATION")
        self.assertEqual(entry["source_sha256"], hashlib.sha256(raw).hexdigest())

    def test_http_url_is_rejected(self):
        with self.assertRaises(RegistryImportError):
            import_token_list("http://tokens.example/list.json", 42161)

    @patch("token_registry_import.urlopen")
    def test_duplicate_json_keys_are_rejected(self, mocked):
        response = unittest.mock.MagicMock()
        response.__enter__.return_value = response
        response.geturl.return_value = "https://tokens.example/list.json"
        response.read.return_value = b'{"tokens":[],"tokens":[]}'
        mocked.return_value = response
        with self.assertRaises(RegistryImportError):
            import_token_list("https://tokens.example/list.json", 42161)


if __name__ == "__main__":
    unittest.main()
