import unittest
from decimal import Decimal as D

from aegis_miner.profitability import ProfitabilityInput, estimate


class ProfitabilityTests(unittest.TestCase):
    def sample(self, **overrides):
        values = dict(
            hashrate_hs=D("10000"),
            power_watts=D("100"),
            electricity_usd_kwh=D("0.10"),
            xmr_price_usd=D("400"),
            network_difficulty=D("800000000000"),
            block_reward_xmr=D("0.6"),
            pool_fee_percent=D("1"),
            other_cost_usd_day=D("0"),
            uptime_percent=D("100"),
        )
        values.update(overrides)
        return ProfitabilityInput(**values)

    def test_estimates_expected_xmr_and_costs(self):
        result = estimate(self.sample())
        self.assertEqual(result.expected_xmr_day, D("0.000648"))
        self.assertEqual(result.electricity_usd_day, D("0.24"))
        self.assertEqual(result.pool_fee_usd_day, result.gross_usd_day * D("0.01"))

    def test_expensive_power_can_make_mining_unprofitable(self):
        result = estimate(self.sample(electricity_usd_kwh=D("5")))
        self.assertFalse(result.profitable)
        self.assertLess(result.net_usd_day, D("0"))

    def test_free_power_is_not_automatically_profitable(self):
        result = estimate(self.sample(
            hashrate_hs=D("1"), electricity_usd_kwh=D("0"),
            other_cost_usd_day=D("1")
        ))
        self.assertFalse(result.profitable)

    def test_uptime_scales_hashrate_and_power_cost(self):
        full = estimate(self.sample())
        half = estimate(self.sample(uptime_percent=D("50")))
        self.assertEqual(half.expected_xmr_day, full.expected_xmr_day / 2)
        self.assertEqual(half.electricity_usd_day, full.electricity_usd_day / 2)

    def test_minimum_profit_threshold_is_enforced(self):
        result = estimate(self.sample(), minimum_profit_usd_day=D("100"))
        self.assertFalse(result.profitable)

    def test_invalid_inputs_rejected(self):
        for overrides in (
            {"hashrate_hs": D("0")},
            {"network_difficulty": D("-1")},
            {"pool_fee_percent": D("101")},
            {"uptime_percent": D("101")},
            {"xmr_price_usd": D("NaN")},
        ):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                estimate(self.sample(**overrides))


if __name__ == "__main__":
    unittest.main()
