import unittest
from unittest.mock import patch

from hyperroute.route_audit import percentile, summarize_samples, run_audit


class RouteAuditTests(unittest.TestCase):
    def test_percentile_uses_nearest_rank(self):
        self.assertEqual(percentile([30, 10, 20, 40], .95), 40.0)
        self.assertIsNone(percentile([], .95))

    def test_unhealthy_endpoint_is_not_eligible(self):
        summary = summarize_samples("https://rpc.invalid", [
            {"ok": False, "latency_ms": 10},
            {"ok": False, "latency_ms": 20},
        ])
        self.assertFalse(summary["eligible"])
        self.assertEqual(summary["success_rate"], 0.0)

    def test_audit_ranks_only_eligible_routes(self):
        good = {"ok": True, "chain_id": 42161, "head_block": 100,
                "latency_ms": 50.0, "gas_price_wei": 1}
        bad = {"ok": False, "latency_ms": 20.0, "error": "timeout"}
        with patch("hyperroute.route_audit.probe", side_effect=[good, bad, good, bad]):
            report = run_audit(["https://good.example", "https://bad.example"], 2, 0)
        self.assertEqual(report["ranking"], ["https://good.example"])
        self.assertEqual(report["endpoints"][1]["success_rate"], 0.0)
        self.assertEqual(report["mode"], "READ_ONLY_EVIDENCE_REPORT")


if __name__ == "__main__":
    unittest.main()
