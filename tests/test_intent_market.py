import unittest
from hyperroute.intent_market import RoutingIntent, ProviderOffer, evaluate_offer, rank_offers, public_decision_record

class IntentMarketTests(unittest.TestCase):
    def setUp(self):
        self.intent = RoutingIntent("job-001", 42161, ("read_rpc", "gas_quote"), 1.0, 1000, .99, .6)

    def offer(self, provider, **changes):
        data = dict(provider_id=provider, chain_id=42161,
            capabilities=("read_rpc", "gas_quote"), service_fee_usd=.10,
            estimated_network_cost_usd=.10, p95_latency_ms=200,
            success_rate=.999, privacy_score=.8, quote_expires_at=2000,
            evidence_ref="measurement:batch-17", enabled=True)
        data.update(changes)
        return ProviderOffer(**data)

    def test_selects_best_quality_cost_tradeoff(self):
        offers = [self.offer("cheap-slow", service_fee_usd=.02, p95_latency_ms=900), self.offer("balanced")]
        ranked = rank_offers(self.intent, offers, now_unix=1000)
        self.assertEqual(ranked[0].provider_id, "balanced")

    def test_rejects_expired_wrong_chain_and_missing_capability(self):
        offers = [self.offer("expired", quote_expires_at=1000), self.offer("wrong-chain", chain_id=1),
                  self.offer("missing-cap", capabilities=("read_rpc",))]
        self.assertEqual(rank_offers(self.intent, offers, now_unix=1000), [])

    def test_rejects_provider_that_exceeds_customer_budget(self):
        decision = evaluate_offer(self.intent, self.offer("over-budget", service_fee_usd=.9,
                                 estimated_network_cost_usd=.2), now_unix=1000)
        self.assertFalse(decision.eligible)
        self.assertIn("total_cost_over_budget", decision.reasons)

    def test_decision_record_discloses_not_signed_proof(self):
        decision = rank_offers(self.intent, [self.offer("balanced")], now_unix=1000)[0]
        record = public_decision_record(self.intent, decision)
        self.assertEqual(record["selected_provider"], "balanced")
        self.assertEqual(record["record_type"], "AUDITABLE_DECISION_NOT_SIGNED_ATTESTATION")

if __name__ == "__main__":
    unittest.main()
