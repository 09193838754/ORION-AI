import unittest
from cloudmine import InputError, evaluate_candidate, rank_candidates

BASE={"coin":"ZEC","hardware_class":"ASIC","hashrate_hs":1e15,"network_hashrate_hs":1e18,"block_reward":3.125,"blocks_per_day":576,"price_usd":50,"power_w":3000,"electricity_usd_kwh":0.10,"pool_fee_pct":1.0}

class CloudMineTests(unittest.TestCase):
    def test_positive_estimate_is_not_execution(self):
        r=evaluate_candidate(BASE); self.assertEqual(r["status"],"POSITIVE_ESTIMATE"); self.assertGreater(r["estimated_net_usd_per_day"],0); self.assertFalse(r["mining_enabled"])
    def test_wrong_hardware(self):
        r=evaluate_candidate(dict(BASE,hardware_class="CPU")); self.assertEqual(r["status"],"HARDWARE_INCOMPATIBLE")
    def test_zero_electricity_allowed(self):
        self.assertEqual(evaluate_candidate(dict(BASE,electricity_usd_kwh=0))["electricity_usd_per_day"],0)
    def test_invalid_fee(self):
        with self.assertRaises(InputError): evaluate_candidate(dict(BASE,pool_fee_pct=100))
    def test_nan_rejected(self):
        with self.assertRaises(InputError): evaluate_candidate(dict(BASE,price_usd=float("nan")))
    def test_local_hashrate_cannot_exceed_network(self):
        with self.assertRaises(InputError): evaluate_candidate(dict(BASE,hashrate_hs=2e18))
    def test_unknown_coin(self):
        with self.assertRaises(InputError): evaluate_candidate(dict(BASE,coin="FAKE"))
    def test_ranking(self):
        r=rank_candidates([dict(BASE,hashrate_hs=1e10),BASE]); self.assertEqual(r["valid_result_count"],2); self.assertEqual(r["best_positive_estimate"]["coin"],"ZEC"); self.assertFalse(r["mining_execution_enabled"])
    def test_malformed_record_reported(self):
        r=rank_candidates([{"coin":"ZEC"}]); self.assertEqual(r["input_error_count"],1); self.assertIsNone(r["best_positive_estimate"])

if __name__=="__main__": unittest.main()
