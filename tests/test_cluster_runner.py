import unittest
from unittest.mock import patch
from pathlib import Path
from aegis_miner.cluster_runner import parse_output, run_cluster

class ClusterRunnerTests(unittest.TestCase):
    def test_parse_native_result(self):
        parsed = parse_output("hashes_checked=12\nresult=RANGE_EXHAUSTED\n")
        self.assertEqual(parsed["hashes_checked"], "12")
        self.assertEqual(parsed["result"], "RANGE_EXHAUSTED")

    def test_rejects_bad_header(self):
        with self.assertRaises(ValueError):
            run_cluster(Path("/missing"), "00", "ff" * 32, 0, 10, 1, 5)

    def test_requires_existing_binary_before_launch(self):
        with self.assertRaises(FileNotFoundError):
            run_cluster(Path("/definitely/missing/aegis"), "00" * 76,
                        "ff" * 32, 0, 10, 1, 5)

if __name__ == "__main__":
    unittest.main()
