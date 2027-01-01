import unittest

from company_os import (
    evaluate_deal, gate_external_action, revenue_status, transition_lead,
)


def complete_deal(**overrides):
    deal = {
        "counterparty_name": "Example DAO",
        "source_url": "https://example.org",
        "scope": "One reporting period, sanitized authorization and receipt exports",
        "jurisdiction": "To be confirmed by counsel",
        "payment_method": "CRYPTO",
        "payment_asset": "USDC",
        "payment_network": "42161",
        "jurisdiction_review": "PASS",
        "sanctions_review": "PASS",
        "counterparty_review": "PASS",
        "tax_review": "PASS",
        "data_consent": "PASS",
        "kyc_review": "NOT_REQUIRED",
    }
    deal.update(overrides)
    return deal


class CompanyOSTests(unittest.TestCase):
    def test_complete_crypto_deal_only_reaches_human_review(self):
        result = evaluate_deal(complete_deal())
        self.assertEqual(result["decision"], "READY_FOR_HUMAN_REVIEW")
        self.assertFalse(result["contract_accepted"])
        self.assertFalse(result["payment_requested"])

    def test_bank_payment_is_blocked(self):
        self.assertEqual(evaluate_deal(complete_deal(payment_method="BANK"))["decision"], "BLOCK")

    def test_non_usdc_asset_is_blocked(self):
        self.assertEqual(evaluate_deal(complete_deal(payment_asset="USDT"))["decision"], "BLOCK")

    def test_unapproved_network_is_blocked(self):
        self.assertEqual(evaluate_deal(complete_deal(payment_network="1"))["decision"], "BLOCK")

    def test_pending_sanctions_review_holds(self):
        self.assertEqual(evaluate_deal(complete_deal(sanctions_review="PENDING"))["decision"], "HOLD")

    def test_failed_sanctions_review_blocks(self):
        self.assertEqual(evaluate_deal(complete_deal(sanctions_review="FAIL"))["decision"], "BLOCK")

    def test_wallet_or_signing_capability_is_blocked(self):
        self.assertEqual(evaluate_deal(complete_deal(signing=True))["decision"], "BLOCK")

    def test_missing_data_holds(self):
        deal = complete_deal()
        del deal["source_url"]
        self.assertEqual(evaluate_deal(deal)["decision"], "HOLD")

    def test_sensitive_action_needs_owner_approval(self):
        self.assertEqual(gate_external_action("send_contract")["decision"], "HOLD")

    def test_approval_is_bound_to_exact_action_and_hash(self):
        approval = {
            "approved": True, "approver": "owner", "action": "send_contract",
            "content_sha256": "a" * 64, "recipient": "legal@example.org",
        }
        result = gate_external_action("send_contract", approval, recipient="legal@example.org", content_sha256="a" * 64)
        self.assertEqual(result["decision"], "READY_FOR_MANUAL_EXECUTION")
        self.assertFalse(result["executed"])
        self.assertEqual(gate_external_action("sign_contract", approval, recipient="legal@example.org", content_sha256="a" * 64)["decision"], "BLOCK")
        self.assertEqual(gate_external_action("send_contract", approval, recipient="other@example.org", content_sha256="a" * 64)["decision"], "BLOCK")
        self.assertEqual(gate_external_action("send_contract", approval, recipient="legal@example.org", content_sha256="b" * 64)["decision"], "BLOCK")

    def test_lead_transition_is_sequential(self):
        self.assertTrue(transition_lead("DISCOVERED", "QUALIFIED")["ok"])
        self.assertFalse(transition_lead("DISCOVERED", "SIGNED")["ok"])

    def test_revenue_requires_user_confirmed_payment(self):
        self.assertEqual(revenue_status("SIGNED", "PENDING"), "CONTRACTED_NOT_RECEIVED")
        self.assertEqual(revenue_status("SIGNED", "USER_CONFIRMED_RECEIVED"), "RECEIVED")
        self.assertEqual(revenue_status("PROPOSED", "USER_CONFIRMED_RECEIVED"), "PROPOSED")


if __name__ == "__main__":
    unittest.main()
