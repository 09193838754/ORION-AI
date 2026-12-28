import unittest
from aegis_miner.virtual_cluster import Virtual100CoreCoordinator

class VirtualClusterTests(unittest.TestCase):
    def test_capacity_is_capped_by_real_workers(self):
        c = Virtual100CoreCoordinator(virtual_slots=100, available_workers=3)
        self.assertEqual(c.capacity, 3)

    def test_ranges_are_non_overlapping_and_bounded(self):
        c = Virtual100CoreCoordinator(nonce_start=10, nonce_stop=25,
                                      chunk_size=6, available_workers=2)
        a, b = c.lease("a"), c.lease("b")
        self.assertEqual((a.start, a.stop), (10, 16))
        self.assertEqual((b.start, b.stop), (16, 22))
        self.assertIsNone(c.lease("c"))
        c.complete("a", a.lease_id, 6)
        d = c.lease("a")
        self.assertEqual((d.start, d.stop), (22, 25))

    def test_found_nonce_stops_new_leases(self):
        c = Virtual100CoreCoordinator(nonce_stop=20, chunk_size=10, available_workers=2)
        a = c.lease("a")
        c.complete("a", a.lease_id, 4, found_nonce=3)
        self.assertIsNone(c.lease("b"))
        self.assertEqual(c.status["found_nonce"], 3)

    def test_stale_lease_is_rejected(self):
        c = Virtual100CoreCoordinator(nonce_stop=10, chunk_size=5)
        a = c.lease("a")
        with self.assertRaises(ValueError):
            c.complete("a", a.lease_id + 1, 1)

    def test_reclaim_requeues_range(self):
        c = Virtual100CoreCoordinator(nonce_stop=20, chunk_size=5)
        a = c.lease("a")
        c.reclaim("a", a.lease_id)
        b = c.lease("b")
        self.assertEqual((b.start, b.stop), (0, 5))

if __name__ == "__main__":
    unittest.main()
