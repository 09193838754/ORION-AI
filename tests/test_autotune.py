import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aegis_miner.ai_optimizer import WorkerConfig
from aegis_miner.autotune import parse_worker_output, run_autotune, run_one


class AutotuneTests(unittest.TestCase):
    def test_parse_worker_output(self):
        parsed = parse_worker_output(
            "hashes_checked=100\nelapsed_seconds=0.1\nhashrate_hps=1000\nresult=RANGE_EXHAUSTED\n"
        )
        self.assertEqual(parsed["hashes_checked"], "100")

    def test_rejects_incomplete_worker_output(self):
        with self.assertRaises(ValueError):
            parse_worker_output("result=RANGE_EXHAUSTED\n")

    def test_rejects_oversized_benchmark(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "worker"
            binary.touch()
            with self.assertRaises(ValueError):
                run_one(binary, WorkerConfig(1, 1024), 0, 10_000_001)

    def test_autotuner_records_measured_power_and_temperature(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "worker"
            binary.touch()
            output = (
                "hashes_checked=100\nelapsed_seconds=0.1\n"
                "hashrate_hps=1000\nresult=RANGE_EXHAUSTED\n"
            )
            with patch("aegis_miner.autotune.subprocess.run") as run:
                run.return_value.stdout = output
                run.return_value.returncode = 0
                report = run_autotune(
                    binary, [1], [1024], 0, 100,
                    lambda config: (50.0, 60.0),
                )
            self.assertEqual(report["trials"][0]["measured_watts"], 50.0)
            self.assertEqual(report["trials"][0]["temperature_c"], 60.0)
            self.assertEqual(report["ai_advisor"]["total_trials"], 1)

    def test_rejects_non_exhausted_benchmark(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "worker"
            binary.touch()
            output = (
                "hashes_checked=1\nelapsed_seconds=0.1\n"
                "hashrate_hps=10\nresult=FOUND\n"
            )
            with patch("aegis_miner.autotune.subprocess.run") as run:
                run.return_value.stdout = output
                run.return_value.returncode = 0
                with self.assertRaises(RuntimeError):
                    run_autotune(binary, [1], [1024], 0, 100,
                                 lambda config: (50.0, 60.0))


if __name__ == "__main__":
    unittest.main()
