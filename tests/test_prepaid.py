import unittest
from hyperroute.prepaid import FeeIntent, PaymentProof, IntentStatus, verify_prepaid_fee, transaction_result_policy

class PrepaidFeeTests(unittest.TestCase):
    def setUp(self):
        self.intent = FeeIntent("job-001", 42161, "USDC", "0xabc", 50000, 2000)
        self.proof = PaymentProof("0xpayment", 42161, "USDC", "0xAbC", 50000, 3, True, True, "job-001")

    def test_no_submission_before_payment(self):
        result = verify_prepaid_fee(self.intent, None, now_unix=1000)
        self.assertFalse(result.can_submit)
        self.assertEqual(result.status, IntentStatus.AWAITING_PAYMENT)

    def test_verified_prepaid_fee_authorizes_submission(self):
        result = verify_prepaid_fee(self.intent, self.proof, now_unix=1000)
        self.assertTrue(result.can_submit)
        self.assertEqual(result.status, IntentStatus.AUTHORIZED)

    def test_wrong_recipient_or_insufficient_confirmations(self):
        bad = PaymentProof(**{**self.proof.__dict__, "recipient": "0xdef"})
        self.assertFalse(verify_prepaid_fee(self.intent, bad, now_unix=1000).can_submit)
        pending = PaymentProof(**{**self.proof.__dict__, "confirmations": 0})
        self.assertFalse(verify_prepaid_fee(self.intent, pending, now_unix=1000).can_submit)

    def test_expired_intent_cannot_be_used(self):
        result = verify_prepaid_fee(self.intent, self.proof, now_unix=2001)
        self.assertEqual(result.status, IntentStatus.EXPIRED)
        self.assertFalse(result.can_submit)

    def test_refund_obligation_is_explicit(self):
        self.assertTrue(transaction_result_policy(submitted=False, receipt_status="pending", service_refund_required=True)["service_fee_refund_due"])

if __name__ == "__main__":
    unittest.main()
