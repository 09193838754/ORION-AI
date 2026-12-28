import unittest
from decimal import Decimal

from aegis_miner.cloud_network import (
    AcceptedShare, CloudNetworkLedger, WorkerRegistration,
)


def worker(name):
    return WorkerRegistration(name, True, True, "rx/0", 40, 2, "eu")


class CloudNetworkTests(unittest.TestCase):
    def test_requires_explicit_owner_consent(self):
        item = WorkerRegistration("node-a", False, True, "rx/0", 40, 2)
        with self.assertRaises(ValueError):
            item.validate()

    def test_requires_provider_permission(self):
        item = WorkerRegistration("node-a", True, False, "rx/0", 40, 2)
        with self.assertRaises(ValueError):
            item.validate()

    def test_cpu_and_thread_limits_are_bounded(self):
        for cpu, threads in ((0, 1), (81, 1), (40, 0), (40, 257)):
            with self.subTest(cpu=cpu, threads=threads):
                with self.assertRaises(ValueError):
                    WorkerRegistration("node-a", True, True, "rx/0",
                                       cpu, threads).validate()

    def test_only_accepted_shares_are_accounted(self):
        ledger = CloudNetworkLedger()
        ledger.register(worker("node-a"))
        with self.assertRaises(ValueError):
            ledger.record_share(AcceptedShare("s1", "node-a", Decimal("2"), False))
        ledger.record_share(AcceptedShare("s1", "node-a", Decimal("2"), True))
        with self.assertRaises(ValueError):
            ledger.record_share(AcceptedShare("s1", "node-a", Decimal("2"), True))

    def test_confirmed_payout_allocated_by_accepted_difficulty(self):
        ledger = CloudNetworkLedger()
        ledger.register(worker("node-a"))
        ledger.register(worker("node-b"))
        ledger.record_share(AcceptedShare("s1", "node-a", Decimal("1"), True))
        ledger.record_share(AcceptedShare("s2", "node-b", Decimal("3"), True))
        result = ledger.allocate_confirmed_payout("pool-payout-1", "4")
        amounts = {row.worker_id: row.amount for row in result}
        self.assertEqual(amounts["node-a"], Decimal("1.00000000"))
        self.assertEqual(amounts["node-b"], Decimal("3.00000000"))

    def test_payout_cannot_be_allocated_twice(self):
        ledger = CloudNetworkLedger()
        ledger.register(worker("node-a"))
        ledger.record_share(AcceptedShare("s1", "node-a", Decimal("1"), True))
        ledger.allocate_confirmed_payout("p1", "1")
        with self.assertRaises(ValueError):
            ledger.allocate_confirmed_payout("p1", "1")

    def test_no_payout_without_accepted_work(self):
        ledger = CloudNetworkLedger()
        with self.assertRaises(ValueError):
            ledger.allocate_confirmed_payout("p1", "1")

    def test_settled_shares_cannot_be_paid_again_in_later_round(self):
        ledger = CloudNetworkLedger()
        ledger.register(worker("node-a"))
        ledger.record_share(AcceptedShare("s1", "node-a", Decimal("1"), True))
        ledger.allocate_confirmed_payout("p1", "1")
        with self.assertRaises(ValueError):
            ledger.allocate_confirmed_payout("p2", "1")
        ledger.record_share(AcceptedShare("s2", "node-a", Decimal("2"), True))
        result = ledger.allocate_confirmed_payout("p3", "2")
        self.assertEqual(result[0].amount, Decimal("2.00000000"))


if __name__ == "__main__":
    unittest.main()
