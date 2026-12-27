import datetime as dt
import unittest
from scanner import score, extract_records, normalize_record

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

    def test_extract_records_accepts_list_and_wrapped_feed(self):
        self.assertEqual(len(extract_records([{"name":"A"}])), 1)
        self.assertEqual(len(extract_records({"data":{"opportunities":[{"title":"B"}]}})), 1)

    def test_immunefi_record_normalizes_without_reward_guess(self):
        now = dt.datetime.now(dt.timezone.utc)
        row = normalize_record({"name":"Example Protocol","slug":"example","max_bounty":5000}, "immunefi", now)
        self.assertEqual(row["title"], "Example Protocol")
        self.assertEqual(row["stated_reward"], 5000)
        self.assertIn("immunefi.com/bug-bounty/example", row["url"])
        self.assertEqual(row["review_status"], "UNVERIFIED_LEAD")

    def test_closed_opportunity_is_excluded(self):
        now = dt.datetime.now(dt.timezone.utc)
        self.assertIsNone(normalize_record({"title":"Bounty","status":"ended"}, "rfpsear.ch", now))

if __name__ == "__main__":
    unittest.main()
