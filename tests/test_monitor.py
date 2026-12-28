import unittest
from unittest.mock import patch

from hyperroute.monitor import percentile, probe


class MonitorTests(unittest.TestCase):
    def test_percentile_uses_nearest_rank(self):
        self.assertEqual(percentile([5.0, 1.0, 3.0, 2.0, 4.0], 0.5), 3.0)
        self.assertEqual(percentile([5.0, 1.0, 3.0, 2.0, 4.0], 0.95), 5.0)
        self.assertIsNone(percentile([], 0.95))

    @patch("hyperroute.monitor.rpc")
    def test_probe_accepts_arbitrum_and_reports_repeated_samples(self, mocked_rpc):
        mocked_rpc.side_effect = [
            "0xa4b1", "0x100", "0x10",
            "0xa4b1", "0x101", "0x11",
            "0xa4b1", "0x102", "0x12",
        ]
        result = probe("https://rpc.example", sample_count=3)
        self.assertTrue(result["ok"])
        self.assertEqual(result["chain_id"], 42161)
        self.assertEqual(result["samples_requested"], 3)
        self.assertEqual(result["samples_succeeded"], 3)
        self.assertEqual(result["success_rate"], 1.0)
        self.assertEqual(result["latest_block"], 258)
        self.assertIsNotNone(result["latency_median_ms"])
        self.assertIsNotNone(result["latency_p95_ms"])

    @patch("hyperroute.monitor.rpc")
    def test_probe_rejects_wrong_chain(self, mocked_rpc):
        mocked_rpc.side_effect = ["0x1", "0x1", "0x1"]
        result = probe("https://wrong-chain.example", sample_count=1)
        self.assertFalse(result["ok"])
        self.assertIsNone(result["chain_id"])
        self.assertEqual(result["samples_succeeded"], 0)
        self.assertIn("wrong_chain:1", result["errors"])


if __name__ == "__main__":
    unittest.main()
