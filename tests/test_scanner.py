import datetime as dt
import unittest
from scanner import score

class ScannerScoreTests(unittest.TestCase):
    def test_explicit_bounty_amount_and_recent_update_scores_high(self):
        now = dt.datetime.now(dt.timezone.utc)
        item = {"title": "USDC bounty for Solidity fix", "updated_at": now.isoformat()}
        points, evidence = score(item, "Reward: $500 USDC", ["bounty"], now)
        self.assertEqual(points, 5)
        self.assertTrue(any("amount-like" in x for x in evidence))

    def test_old_issue_is_not_given_freshness_point(self):
        now = dt.datetime.now(dt.timezone.utc)
        old = (now - dt.timedelta(days=90)).isoformat()
        item = {"title": "Grant opportunity", "updated_at": old}
        points, evidence = score(item, "", [], now)
        self.assertEqual(points, 1)
        self.assertTrue(any("older lead" in x for x in evidence))

if __name__ == "__main__":
    unittest.main()
