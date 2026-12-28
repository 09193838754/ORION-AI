import hashlib
import unittest

from aegis_miner.sha256d import MAX_TARGET, double_sha256, scan_nonce


class Sha256dCoreTests(unittest.TestCase):
    def test_double_sha256_matches_hashlib(self):
        payload = b"AEGIS transparent proof-of-work core"
        expected = hashlib.sha256(hashlib.sha256(payload).digest()).digest()
        self.assertEqual(double_sha256(payload), expected)

    def test_finds_nonce_when_target_is_maximum(self):
        result = scan_nonce(bytes(76), MAX_TARGET, 0, 4)
        self.assertTrue(result.found)
        self.assertEqual(result.nonce, 0)
        self.assertEqual(result.hashes_checked, 1)
        self.assertEqual(result.next_nonce, 1)

    def test_reports_exhausted_range(self):
        result = scan_nonce(bytes(76), 0, 0, 3)
        self.assertFalse(result.found)
        self.assertIsNone(result.nonce)
        self.assertEqual(result.hashes_checked, 3)
        self.assertEqual(result.next_nonce, 3)

    def test_rejects_wrong_header_prefix_length(self):
        with self.assertRaises(ValueError):
            scan_nonce(b"short", MAX_TARGET, 0, 1)

    def test_rejects_invalid_target(self):
        with self.assertRaises(ValueError):
            scan_nonce(bytes(76), -1, 0, 1)

    def test_rejects_invalid_nonce_range(self):
        with self.assertRaises(ValueError):
            scan_nonce(bytes(76), MAX_TARGET, 2, 1)


if __name__ == "__main__":
    unittest.main()
