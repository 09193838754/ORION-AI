import unittest
from hyperroute.network import ARBITRUM_ROUTES, plan_network, rank_observed_routes


class NetworkPlannerTests(unittest.TestCase):
    def test_only_arbitrum_supported(self):
        self.assertEqual(plan_network(1)["status"], "UNSUPPORTED_CHAIN")

    def test_direct_sequencer_is_submission_only(self):
        direct = next(r for r in ARBITRUM_ROUTES if r.role == "submission_only")
        self.assertFalse(direct.supports_read)
        self.assertTrue(direct.supports_submit)

    def test_rank_uses_lag_then_latency(self):
        routes = [
            {"name": "fast_but_stale", "ok": True, "chain_id": 42161, "latency_ms": 5, "head_lag_blocks": 2},
            {"name": "fresh", "ok": True, "chain_id": 42161, "latency_ms": 80, "head_lag_blocks": 0},
            {"name": "wrong_chain", "ok": True, "chain_id": 1, "latency_ms": 1, "head_lag_blocks": 0},
        ]
        ranked = rank_observed_routes(routes)
        self.assertEqual([r["name"] for r in ranked], ["fresh", "fast_but_stale"])


if __name__ == "__main__":
    unittest.main()
