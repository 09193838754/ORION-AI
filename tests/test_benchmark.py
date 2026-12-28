import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from aegis_miner.benchmark import benchmark, parse_worker_output


class NativeBenchmarkTests(unittest.TestCase):
    def test_parser_requires_all_measurements(self):
        with self.assertRaises(ValueError):
            parse_worker_output("hashes_checked=5\nresult=RANGE_EXHAUSTED\n")

    def test_benchmark_ranks_measured_throughput(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "worker"
            binary.write_text("test")
            def fake_run(command, **kwargs):
                threads = int(command[-2])
                chunk = int(command[-1])
                class Completed:
                    stdout = (
                        f"hashes_checked=100\nelapsed_seconds=1.0\n"
                        f"hashrate_hps={threads * 100 + chunk / 1000}\n"
                        "result=RANGE_EXHAUSTED\n"
                    )
                return Completed()
            with patch("aegis_miner.benchmark.subprocess.run", side_effect=fake_run):
                result = benchmark(binary, "00" * 76, "00" * 32,
                                   100, [1, 2], [10, 20])
            self.assertEqual(len(result["trials"]), 4)
            self.assertEqual(result["recommended_config"]["threads"], 2)
            self.assertEqual(result["recommended_config"]["chunk_size"], 20)

    def test_rejects_virtual_threads_above_host_cap(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "worker"
            binary.write_text("test")
            with patch("aegis_miner.benchmark.os.cpu_count", return_value=2):
                with self.assertRaises(ValueError):
                    benchmark(binary, "00" * 76, "00" * 32,
                              10, [3], [5])


if __name__ == "__main__":
    unittest.main()
