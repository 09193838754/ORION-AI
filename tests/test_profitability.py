import unittest
from decimal import Decimal as D
from aegis_miner.profitability import ProfitabilityInput, estimate

class ProfitabilityTests(unittest.TestCase):
    def sample(self, **overrides):
        values=dict(hashrate_hs=D("10000"),power_watts=D("100"),electricity_usd_kwh=D("0.10"),
            xmr_price_usd=D("400"),network_difficulty=D("800000000000"),block_reward_xmr=D("0.6"),
            pool_fee_percent=D("1"),other_cost_usd_day=D("0"),uptime_percent=D("100"))
        values.update(overrides)
        return ProfitabilityInput(**values)
    def test_estimates_expected_xmr_and_costs(self):
        r=estimate(self.sample()); self.assertEqual(r.expected_xmr_day,D("0.000648"))
        self.assertEqual(r.electricity_usd_day,D("0.24")); self.assertEqual(r.pool_fee_usd_day,r.gross_usd_day*D("0.01"))
    def test_expensive_power_is_unprofitable(self):
        r=estimate(self.sample(electricity_usd_kwh=D("5"))); self.assertFalse(r.profitable); self.assertLess(r.net_usd_day,D("0"))
    def test_free_power_is_not_automatically_profitable(self):
        r=estimate(self.sample(hashrate_hs=D("1"),electricity_usd_kwh=D("0"),other_cost_usd_day=D("1"))); self.assertFalse(r.profitable)
    def test_uptime_scales_hashrate_and_power(self):
        full=estimate(self.sample()); half=estimate(self.sample(uptime_percent=D("50")))
        self.assertEqual(half.expected_xmr_day,full.expected_xmr_day/2); self.assertEqual(half.electricity_usd_day,full.electricity_usd_day/2)
    def test_break_even_is_invariant_to_uptime(self):
        full=estimate(self.sample()); half=estimate(self.sample(uptime_percent=D("50")))
        self.assertEqual(half.break_even_electricity_usd_kwh,full.break_even_electricity_usd_kwh)
    def test_minimum_profit_threshold(self):
        self.assertFalse(estimate(self.sample(),minimum_profit_usd_day=D("100")).profitable)
    def test_invalid_inputs(self):
        for x in ({"hashrate_hs":D("0")},{"network_difficulty":D("-1")},{"pool_fee_percent":D("101")},{"uptime_percent":D("101")},{"xmr_price_usd":D("NaN")}):
            with self.subTest(x=x),self.assertRaises(ValueError): estimate(self.sample(**x))
if __name__=="__main__": unittest.main()
