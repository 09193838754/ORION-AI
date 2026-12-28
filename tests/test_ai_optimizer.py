import unittest

from aegis_miner.ai_optimizer import (
    AdaptiveWorkerAdvisor,
    Measurement,
    WorkerConfig,
    estimate_net_profit_per_day,
)


class AdaptiveAdvisorTests(unittest.TestCase):
    def setUp(self):
        self.a = WorkerConfig(threads=2, chunk_size=1024)
        self.b = WorkerConfig(threads=4, chunk_size=4096)
        self.advisor = AdaptiveWorkerAdvisor([self.a, self.b])

    def test_recommends_untried_candidates_first(self):
        self.assertEqual(self.advisor.recommend(), self.a)
        self.advisor.record(self.a, Measurement(1000, 50, 55))
        self.assertEqual(self.advisor.recommend(), self.b)

    def test_learns_efficiency_and_reports_trials(self):
        self.advisor.record(self.a, Measurement(1000, 100, 55))
        self.advisor.record(self.b, Measurement(1200, 40, 55))
        report = self.advisor.report()
        self.assertEqual(report["total_trials"], 2)
        self.assertEqual(report["recommended_config"], {"threads": 4, "chunk_size": 4096})

    def test_thermal_limit_recommends_stop(self):
        reward = self.advisor.record(self.a, Measurement(1000, 50, 90))
        self.assertEqual(reward, 0.0)
        self.assertTrue(self.advisor.safety_stop_recommended)

    def test_rejected_ratio_recommends_stop(self):
        self.advisor.record(self.a, Measurement(1000, 50, 55, 0.10))
        self.assertTrue(self.advisor.safety_stop_recommended)

    def test_invalid_measurement_rejected(self):
        with self.assertRaises(ValueError):
            Measurement(100, 0, 50)

    def test_profit_uses_measured_power_and_observed_revenue(self):
        result = estimate_net_profit_per_day(
            observed_revenue_per_day=2.0,
            average_watts=100,
            electricity_price_per_kwh=0.2,
        )
        self.assertAlmostEqual(result["energy_kwh_per_day"], 2.4)
        self.assertAlmostEqual(result["electricity_cost_per_day"], 0.48)
        self.assertAlmostEqual(result["net_before_other_costs_per_day"], 1.52)


if __name__ == "__main__":
    unittest.main()
