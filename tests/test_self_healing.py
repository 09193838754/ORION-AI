import unittest
from aegis_miner.self_healing import run_with_restarts


class SelfHealingTests(unittest.TestCase):
    def test_restarts_then_recovers(self):
        codes = iter([1, 2, 0])
        delays = []
        result = run_with_restarts(["xmrig"], max_restarts=3,
                                   run=lambda cmd: next(codes),
                                   sleep=delays.append)
        self.assertEqual((result.exit_code, result.attempts, result.restarts, result.exhausted),
                         (0, 3, 2, False))
        self.assertEqual(delays, [2.0, 4.0])

    def test_stops_after_restart_budget(self):
        result = run_with_restarts(["xmrig"], max_restarts=2,
                                   run=lambda cmd: 1, sleep=lambda _: None)
        self.assertEqual(result.attempts, 3)
        self.assertEqual(result.restarts, 2)
        self.assertTrue(result.exhausted)
        self.assertEqual(result.exit_code, 1)

    def test_clean_exit_is_not_restarted(self):
        result = run_with_restarts(["xmrig"], run=lambda cmd: 0,
                                   sleep=lambda _: self.fail("must not sleep"))
        self.assertEqual(result.attempts, 1)
        self.assertEqual(result.restarts, 0)

    def test_invalid_command_rejected(self):
        with self.assertRaises(ValueError):
            run_with_restarts([], run=lambda cmd: 0)


if __name__ == "__main__":
    unittest.main()
