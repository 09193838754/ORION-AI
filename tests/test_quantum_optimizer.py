import unittest

from quantum_optimizer import optimize_candidates


class QuantumInspiredOptimizerTests(unittest.TestCase):
    def test_selects_best_stress_tested_candidate(self):
        assessments = [
            {"candidate_index": 0, "coin": "ZEC", "decision": "ELIGIBLE_FOR_HUMAN_REVIEW", "stress_net_usd_per_day": 8.0},
            {"candidate_index": 1, "coin": "XMR", "decision": "ELIGIBLE_FOR_HUMAN_REVIEW", "stress_net_usd_per_day": 15.0},
            {"candidate_index": 2, "coin": "RVN", "decision": "WATCH_ONLY", "stress_net_usd_per_day": 90.0},
        ]
        result = optimize_candidates(assessments, seed=11)
        self.assertEqual(result["selected_candidate_index"], 1)
        self.assertFalse(result["quantum_hardware_used"])
        self.assertFalse(result["mining_execution_enabled"])

    def test_no_eligible_candidate(self):
        result = optimize_candidates([{"decision": "WATCH_ONLY"}])
        self.assertIsNone(result["selected_candidate"])
        self.assertEqual(result["decision"], "NO_SAFE_CANDIDATE")

    def test_deterministic_seed(self):
        rows = [
            {"candidate_index": i, "coin": "ZEC", "decision": "ELIGIBLE_FOR_HUMAN_REVIEW", "stress_net_usd_per_day": float(i + 1)}
            for i in range(4)
        ]
        self.assertEqual(
            optimize_candidates(rows, seed=23),
            optimize_candidates(rows, seed=23),
        )

    def test_rejects_invalid_sweeps(self):
        with self.assertRaises(ValueError):
            optimize_candidates([], sweeps=0)


if __name__ == "__main__":
    unittest.main()
