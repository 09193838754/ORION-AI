import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from aegis_miner.ai_optimizer import WorkerConfig
from aegis_miner.randomx_autotune import run_randomx_autotune, run_randomx_trial


class RandomXAutotuneTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.binary = Path(self.temp.name) / "aegis_randomx_worker"
        self.binary.touch()
        self.kwargs = {
            "blob_hex": "00" * 76, "seed_key_hex": "11" * 32,
            "nonce_offset": 39, "start": 0, "stop": 100,
        }

    def tearDown(self):
        self.temp.cleanup()

    def test_runs_finite_randomx_benchmark_with_zero_target(self):
        output = (
            "algorithm=RandomX\nhashes_checked=100\nelapsed_seconds=1.0\n"
            "hashrate_hps=100.0\nresult=RANGE_EXHAUSTED\n"
        )
        with patch("aegis_miner.randomx_autotune.subprocess.run") as run:
            run.return_value.stdout = output
            result = run_randomx_trial(self.binary, WorkerConfig(1, 64), **self.kwargs)
        self.assertEqual(result["algorithm"], "RandomX")
        self.assertEqual(run.call_args.args[0][4], "00" * 32)

    def test_rejects_found_result(self):
        output = (
            "algorithm=RandomX\nhashes_checked=1\nelapsed_seconds=1.0\n"
            "hashrate_hps=1.0\nresult=FOUND\n"
        )
        with patch("aegis_miner.randomx_autotune.subprocess.run") as run:
            run.return_value.stdout = output
            with self.assertRaises(RuntimeError):
                run_randomx_trial(self.binary, WorkerConfig(1, 64), **self.kwargs)

    def test_ai_tuner_records_power_and_temperature(self):
        output = (
            "algorithm=RandomX\nhashes_checked=100\nelapsed_seconds=1.0\n"
            "hashrate_hps=100.0\nresult=RANGE_EXHAUSTED\n"
        )
        with patch("aegis_miner.randomx_autotune.subprocess.run") as run:
            run.return_value.stdout = output
            report = run_randomx_autotune(
                self.binary, [1], [64], **self.kwargs,
                measurement_reader=lambda config: (42.0, 61.0),
            )
        self.assertEqual(report["trials"][0]["measured_watts"], 42.0)
        self.assertEqual(report["trials"][0]["temperature_c"], 61.0)
        self.assertEqual(report["ai_advisor"]["total_trials"], 1)

    def test_rejects_invalid_nonce_field(self):
        with self.assertRaises(ValueError):
            run_randomx_trial(
                self.binary, WorkerConfig(1, 64),
                **{**self.kwargs, "nonce_offset": 1000},
            )


if __name__ == "__main__":
    unittest.main()
