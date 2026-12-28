import hashlib
import json
import unittest
from unittest.mock import MagicMock, patch

from token_registry_import import (
    RegistryImportError, _ApprovedRedirectHandler, _approved_host_url,
    import_token_list,
)

TOKEN = "0x" + "a" * 40
URL = "https://tokens.coingecko.com/arbitrum-one/all.json"


class TokenRegistryImportTests(unittest.TestCase):
    def _mock_opener(self, raw, final_url=URL):
        response = MagicMock()
        response.__enter__.return_value = response
        response.geturl.return_value = final_url
        response.read.return_value = raw
        opener = MagicMock()
        opener.open.return_value = response
        return opener

    @patch("token_registry_import.build_opener")
    def test_imported_entries_are_unapproved_and_have_digest(self, mocked):
        raw = json.dumps({"tokens": [
            {"chainId": 42161, "address": TOKEN, "symbol": "TEST", "decimals": 6},
            {"chainId": 137, "address": "0x" + "b" * 40, "symbol": "OTHER", "decimals": 18},
        ]}).encode()
        opener = self._mock_opener(raw)
        mocked.return_value = opener
        result = import_token_list(URL, 42161)
        self.assertEqual(result["candidate_count"], 1)
        entry = result["token_registry"][0]
        self.assertFalse(entry["approved"])
        self.assertEqual(entry["review_status"], "PENDING_HUMAN_VERIFICATION")
        self.assertEqual(entry["source_sha256"], hashlib.sha256(raw).hexdigest())
        opener.open.assert_called_once()

    @patch("token_registry_import.build_opener")
    def test_http_redirect_final_url_is_rejected(self, mocked):
        opener = self._mock_opener(b'{"tokens":[]}', "http://tokens.coingecko.com/list.json")
        mocked.return_value = opener
        with self.assertRaises(RegistryImportError):
            import_token_list(URL, 42161)

    @patch("token_registry_import.build_opener")
    def test_cross_host_final_url_is_rejected(self, mocked):
        opener = self._mock_opener(b'{"tokens":[]}', "https://attacker.example/list.json")
        mocked.return_value = opener
        with self.assertRaises(RegistryImportError):
            import_token_list(URL, 42161)

    def test_redirect_handler_rejects_external_host_before_following(self):
        handler = _ApprovedRedirectHandler()
        with self.assertRaises(RegistryImportError):
            handler.redirect_request(None, None, 302, "Found", {}, "https://attacker.example/steal")

    def test_redirect_handler_rejects_http_downgrade_before_following(self):
        handler = _ApprovedRedirectHandler()
        with self.assertRaises(RegistryImportError):
            handler.redirect_request(None, None, 302, "Found", {}, "http://tokens.coingecko.com/list.json")

    @patch("token_registry_import.build_opener")
    def test_oversized_token_list_is_rejected(self, mocked):
        mocked.return_value = self._mock_opener(b"x" * (5 * 1024 * 1024 + 1))
        with self.assertRaises(RegistryImportError):
            import_token_list(URL, 42161)

    def test_http_url_is_rejected(self):
        with self.assertRaises(RegistryImportError):
            import_token_list("http://tokens.coingecko.com/arbitrum-one/all.json", 42161)

    def test_unapproved_host_is_rejected(self):
        with self.assertRaises(RegistryImportError):
            import_token_list("https://attacker.example/token-list.json", 42161)

    def test_invalid_port_is_rejected_without_exception_leak(self):
        self.assertFalse(_approved_host_url("https://tokens.coingecko.com:bad/list.json"))
        with self.assertRaises(RegistryImportError):
            import_token_list("https://tokens.coingecko.com:bad/list.json", 42161)

    @patch("token_registry_import.build_opener")
    def test_duplicate_json_keys_are_rejected(self, mocked):
        mocked.return_value = self._mock_opener(b'{"tokens":[],"tokens":[]}')
        with self.assertRaises(RegistryImportError):
            import_token_list(URL, 42161)


if __name__ == "__main__":
    unittest.main()
