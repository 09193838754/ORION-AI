import unittest
from unittest.mock import patch
from hyperroute.quote import CHAIN_ID, quote


class HyperRouteTests(unittest.TestCase):
    def test_chain_id_is_arbitrum_one(self):
        self.assertEqual(int(CHAIN_ID, 16), 42161)

    @patch("hyperroute.quote.probe")
    def test_rank_prefers_lower_latency_when_heads_match(self, probe):
        probe.side_effect = [
            {"url": "slow", "ok": True, "head_block": 100, "latency_ms": 90, "gas_price_wei": 1, "estimated_gas_limit": None, "estimated_execution_cost_eth": None},
            {"url": "fast", "ok": True, "head_block": 100, "latency_ms": 20, "gas_price_wei": 1, "estimated_gas_limit": None, "estimated_execution_cost_eth": None},
        ]
        result = quote(["slow", "fast"])
        self.assertEqual(result["best_observed_route"], "fast")
        self.assertEqual(result["mode"], "READ_ONLY_QUOTE")


if __name__ == "__main__":
    unittest.main()
