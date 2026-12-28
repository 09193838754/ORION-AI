import json
import unittest

from aegis_miner.monero_stratum import (
    StratumProtocolError, parse_job_notification, parse_login_response,
    parse_message, parse_submit_response, worker_compatibility,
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
        self.assertFalse(compatibility["compatible_for_native_scan"])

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


if __name__ == "__main__":
    unittest.main()
