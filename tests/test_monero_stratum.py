import json
import unittest

from aegis_miner.monero_stratum import (
    StratumProtocolError, parse_job_notification, parse_login_response,
    parse_message, parse_submit_response, worker_compatibility, StratumJobTracker,\n    pool_target_to_xmrig_u64,
)

BLOB = "00" * 76
SEED = "11" * 32
JOB = {"job_id": "job-1", "blob": BLOB, "target": "b88d0600",
       "seed_hash": SEED, "algo": "rx/0", "height": 3}


class MoneroStratumParserTests(unittest.TestCase):
    def test_login_response(self):
        msg = parse_message(json.dumps({
            "id": 1, "jsonrpc": "2.0", "error": None,
            "result": {"id": "session-1", "status": "OK", "job": JOB},
        }))
        session = parse_login_response(msg)
        self.assertEqual(session.session_id, "session-1")
        self.assertEqual(session.job.target_hex_le, "b88d0600")

    def test_job_notification(self):
        job = parse_job_notification({"method": "job", "params": JOB})
        self.assertEqual(job.job_id, "job-1")
        self.assertEqual(job.seed_hash_hex, SEED)

    def test_four_byte_target_is_not_falsely_promoted_to_256_bit(self):
        job = parse_job_notification({"method": "job", "params": JOB})
        compatibility = worker_compatibility(job)
        self.assertIsNone(job.worker_target256_be)
        self.assertTrue(compatibility["compatible_for_native_scan"])
        self.assertEqual(compatibility["nonce_offset"], 39)
        self.assertEqual(compatibility["worker_target_hex_le"], "b88d0600")
        self.assertEqual(compatibility["worker_target64"], pool_target_to_xmrig_u64("b88d0600"))

    def test_rejects_bad_target_size(self):
        bad = {**JOB, "target": "ff" * 32}
        with self.assertRaises(StratumProtocolError):
            parse_job_notification({"method": "job", "params": bad})

    def test_rejects_bad_blob_hex(self):
        bad = {**JOB, "blob": "zz" * 76}
        with self.assertRaises(StratumProtocolError):
            parse_job_notification({"method": "job", "params": bad})

    def test_rejects_wrong_login_id(self):
        msg = {"id": 9, "error": None, "result": {
            "id": "s", "status": "OK", "job": JOB}}
        with self.assertRaises(StratumProtocolError):
            parse_login_response(msg, expected_id=1)

    def test_submit_response_only_reports_pool_acceptance(self):
        self.assertTrue(parse_submit_response(
            {"id": 2, "error": None, "result": {"status": "OK"}}, expected_id=2))
        self.assertFalse(parse_submit_response(
            {"id": 2, "error": {"message": "low difficulty"}}, expected_id=2))

    def test_rejects_oversized_message(self):
        with self.assertRaises(StratumProtocolError):
            parse_message(" " * (64 * 1024 + 1))


    def test_tracker_requires_login_before_job_notifications(self):
        tracker = StratumJobTracker()
        with self.assertRaises(StratumProtocolError):
            tracker.accept_notification({"method": "job", "params": JOB})

    def test_tracker_applies_login_job_and_replaces_changed_job(self):
        tracker = StratumJobTracker()
        login = {"id": 1, "error": None, "result": {
            "id": "session-1", "status": "OK", "job": JOB}}
        tracker.accept_login(login)
        self.assertEqual(tracker.generation, 1)
        self.assertEqual(tracker.current_job.job_id, "job-1")

        # An identical notification is a no-op.
        self.assertFalse(tracker.accept_notification({"method": "job", "params": JOB}))
        self.assertEqual(tracker.generation, 1)

        replacement = {**JOB, "job_id": "job-2", "height": 4}
        changed = tracker.accept_notification({"method": "job", "params": replacement})
        self.assertTrue(changed)
        self.assertEqual(tracker.current_job.job_id, "job-2")
        self.assertEqual(tracker.generation, 2)

    def test_tracker_relogin_replaces_session_and_job(self):
        tracker = StratumJobTracker()
        first = {"id": 1, "error": None, "result": {
            "id": "session-1", "status": "OK", "job": JOB}}
        tracker.accept_login(first)
        second_job = {**JOB, "job_id": "job-new"}
        second = {"id": 1, "error": None, "result": {
            "id": "session-2", "status": "OK", "job": second_job}}
        tracker.accept_login(second)
        self.assertEqual(tracker.session.session_id, "session-2")
        self.assertEqual(tracker.current_job.job_id, "job-new")
        self.assertEqual(tracker.generation, 2)

    def test_pool_target_expansion_matches_audited_integer_formula(self):
        target32 = int.from_bytes(bytes.fromhex("b88d0600"), "little")
        expected = 0xFFFFFFFFFFFFFFFF // (0xFFFFFFFF // target32)
        self.assertEqual(pool_target_to_xmrig_u64("b88d0600"), expected)

    def test_pool_target_zero_is_rejected(self):
        with self.assertRaises(StratumProtocolError):
            pool_target_to_xmrig_u64("00000000")

    def test_missing_algorithm_or_seed_fails_closed(self):
        no_algo = parse_job_notification({"method": "job", "params": {**JOB, "algo": None}})
        self.assertFalse(worker_compatibility(no_algo)["compatible_for_native_scan"])
        no_seed = parse_job_notification({"method": "job", "params": {**JOB, "seed_hash": None}})
        self.assertFalse(worker_compatibility(no_seed)["compatible_for_native_scan"])


if __name__ == "__main__":
    unittest.main()
