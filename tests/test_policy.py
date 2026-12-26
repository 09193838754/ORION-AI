import unittest
from hyperroute.policy import (
    RouteObservation, rank_routes, quote_service_fee_usd,
    fee_collection_eligibility,
)


class AdaptivePolicyTests(unittest.TestCase):
    def test_prefers_fresh_reliable_route_over_fast_stale_route(self):
        observations = [
            RouteObservation("stale-fast", 42161, 10, 100, 4, .999, .001),
            RouteObservation("fresh-steady", 42161, 80, 300, 0, .999, .001),
        ]
        ranked = rank_routes(observations)
        self.assertEqual(ranked[0].name, "fresh-steady")

    def test_rejects_wrong_chain_and_low_reliability(self):
        observations = [
            RouteObservation("wrong-chain", 1, 10, 100, 0, .999, .001),
            RouteObservation("flaky", 42161, 10, 100, 0, .90, .10),
        ]
        self.assertEqual(rank_routes(observations), [])

    def test_fee_is_capped_and_never_charged_by_quote(self):
        self.assertEqual(quote_service_fee_usd(1000), .5)
        self.assertEqual(quote_service_fee_usd(1_000_000), 2.0)
        self.assertEqual(quote_service_fee_usd(0), 0.0)

    def test_fee_requires_success_opt_in_and_verified_destination(self):
        args = dict(receipt_status="success", user_opt_in=True,
                    fee_quote_usd=.05, destination_verified=True)
        self.assertTrue(fee_collection_eligibility(**args)["eligible"])
        args["user_opt_in"] = False
        self.assertFalse(fee_collection_eligibility(**args)["eligible"])


if __name__ == "__main__":
    unittest.main()