import unittest
from guardian import has_degrading_warnings


class GuardianWarningClassificationTests(unittest.TestCase):
    def test_github_rate_limit_is_noncritical_when_independent_feed_has_data(self):
        warnings = [{"source": "github_issues", "error": "HTTP 403 rate limit exceeded"}]
        counts = {"immunefi": 14, "rfpsear.ch": 2, "github_issues": 0}
        self.assertFalse(has_degrading_warnings(warnings, counts))

    def test_github_rate_limit_is_degraded_when_no_independent_feed_has_data(self):
        warnings = [{"source": "github_issues", "error": "HTTP 403 rate limit exceeded"}]
        counts = {"immunefi": 0, "rfpsear.ch": 0, "github_issues": 0}
        self.assertTrue(has_degrading_warnings(warnings, counts))

    def test_primary_feed_warning_remains_degraded(self):
        warnings = [{"source": "immunefi", "error": "feed unavailable"}]
        counts = {"immunefi": 0, "rfpsear.ch": 7, "github_issues": 3}
        self.assertTrue(has_degrading_warnings(warnings, counts))

    def test_no_warnings_is_not_degraded(self):
        self.assertFalse(has_degrading_warnings([], {"immunefi": 1, "rfpsear.ch": 0}))


if __name__ == "__main__":
    unittest.main()
