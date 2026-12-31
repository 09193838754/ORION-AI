import unittest

from evidence_conformance import payload_sha256, validate_package


def make_record(record_id="r1", sequence=1, payload=None, observed_at="2027-01-01T00:00:00Z"):
    data = payload if payload is not None else {"event": "payout"}
    return {
        "record_id": record_id,
        "sequence": sequence,
        "observed_at": observed_at,
        "source_ref": "authorized-export:batch-01",
        "payload": data,
        "payload_sha256": payload_sha256(data),
    }


def make_package(records=None):
    return {
        "generated_at": "2027-01-01T00:05:00Z",
        "expected_record_ids": ["r1"],
        "disclosure_profile": {
            "allowed_fields": ["event"],
            "max_age_seconds": 600,
        },
        "records": records if records is not None else [make_record()],
    }


class EvidenceConformanceTests(unittest.TestCase):
    def test_valid_package_passes(self):
        result = validate_package(make_package())
        self.assertEqual(result["status"], "pass")
        self.assertEqual(result["findings"], [])

    def test_payload_hash_mismatch_fails(self):
        record = make_record()
        record["payload_sha256"] = "0" * 64
        result = validate_package(make_package([record]))
        self.assertEqual(result["status"], "fail")
        self.assertIn("PAYLOAD_HASH_MISMATCH", {x["code"] for x in result["findings"]})

    def test_undeclared_field_is_rejected(self):
        record = make_record(payload={"event": "payout", "account": "private"})
        result = validate_package(make_package([record]))
        self.assertIn("DISCLOSURE_FIELD_LEAK", {x["code"] for x in result["findings"]})

    def test_missing_expected_record_is_reported(self):
        result = validate_package(make_package([]))
        self.assertIn("EXPECTED_RECORD_MISSING", {x["code"] for x in result["findings"]})

    def test_duplicate_record_id_is_rejected(self):
        result = validate_package(make_package([make_record(), make_record(sequence=2)]))
        self.assertIn("RECORD_DUPLICATE", {x["code"] for x in result["findings"]})

    def test_reordered_records_are_rejected(self):
        result = validate_package(make_package([
            make_record("r2", 2),
            make_record("r1", 1),
        ]))
        self.assertIn("RECORDS_REORDERED", {x["code"] for x in result["findings"]})

    def test_duplicate_sequence_numbers_are_rejected(self):
        result = validate_package(make_package([
            make_record("r1", 1),
            make_record("r2", 1),
        ]))
        self.assertIn("SEQUENCE_DUPLICATE", {x["code"] for x in result["findings"]})

    def test_stale_record_is_warning_not_silent_pass(self):
        result = validate_package(make_package([
            make_record(observed_at="2026-12-31T23:00:00Z")
        ]))
        self.assertEqual(result["status"], "pass")
        self.assertIn("EVIDENCE_STALE", {x["code"] for x in result["findings"]})

    def test_missing_provenance_fails(self):
        record = make_record()
        record["source_ref"] = ""
        result = validate_package(make_package([record]))
        self.assertIn("PROVENANCE_MISSING", {x["code"] for x in result["findings"]})


if __name__ == "__main__":
    unittest.main()
