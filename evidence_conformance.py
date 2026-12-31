"""Offline, deterministic conformance checks for exported evidence packages.

This module does not connect to Canton, RPC endpoints, wallets, or private data.
It validates only a JSON package supplied by the operator.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def canonical_json(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def payload_sha256(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload)).hexdigest()


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def validate_package(package: Any) -> dict[str, Any]:
    findings: list[dict[str, str]] = []

    def add(code: str, severity: str, record_id: str, detail: str) -> None:
        findings.append({
            "code": code,
            "severity": severity,
            "record_id": record_id,
            "detail": detail,
        })

    if not isinstance(package, dict):
        add("PACKAGE_INVALID", "error", "", "Package root must be a JSON object.")
        return {"status": "fail", "findings": findings}

    generated_at = _parse_time(package.get("generated_at"))
    if generated_at is None:
        add("GENERATED_AT_INVALID", "error", "", "generated_at must be an ISO-8601 timestamp with timezone.")

    expected = package.get("expected_record_ids", [])
    if not isinstance(expected, list) or any(not isinstance(x, str) or not x for x in expected):
        add("EXPECTED_IDS_INVALID", "error", "", "expected_record_ids must be a list of non-empty strings.")
        expected = []
    if len(expected) != len(set(expected)):
        add("EXPECTED_IDS_DUPLICATE", "error", "", "expected_record_ids contains duplicates.")

    profile = package.get("disclosure_profile", {})
    if not isinstance(profile, dict) or not isinstance(profile.get("allowed_fields", []), list):
        add("DISCLOSURE_PROFILE_INVALID", "error", "", "disclosure_profile.allowed_fields must be a list.")
        allowed_fields: set[str] = set()
    else:
        raw_allowed = profile.get("allowed_fields", [])
        allowed_fields = {x for x in raw_allowed if isinstance(x, str)}
        if len(allowed_fields) != len(raw_allowed):
            add("DISCLOSURE_FIELDS_INVALID", "error", "", "All allowed_fields entries must be strings.")

    max_age = profile.get("max_age_seconds") if isinstance(profile, dict) else None
    if max_age is not None and (not isinstance(max_age, int) or isinstance(max_age, bool) or max_age < 0):
        add("MAX_AGE_INVALID", "error", "", "max_age_seconds must be a non-negative integer.")
        max_age = None

    records = package.get("records")
    if not isinstance(records, list):
        add("RECORDS_INVALID", "error", "", "records must be a list.")
        records = []

    seen: set[str] = set()
    present: set[str] = set()
    sequences: list[tuple[int, str]] = []

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            add("RECORD_INVALID", "error", str(index), "Record must be a JSON object.")
            continue

        record_id = record.get("record_id")
        rid = record_id if isinstance(record_id, str) and record_id else str(index)
        if not isinstance(record_id, str) or not record_id:
            add("RECORD_ID_INVALID", "error", rid, "record_id must be a non-empty string.")
        else:
            present.add(record_id)
            if record_id in seen:
                add("RECORD_DUPLICATE", "error", record_id, "record_id appears more than once.")
            seen.add(record_id)

        sequence = record.get("sequence")
        if not isinstance(sequence, int) or isinstance(sequence, bool):
            add("SEQUENCE_INVALID", "error", rid, "sequence must be an integer.")
        else:
            sequences.append((sequence, rid))

        if not isinstance(record.get("source_ref"), str) or not record.get("source_ref", "").strip():
            add("PROVENANCE_MISSING", "error", rid, "source_ref is required to trace the record to an authorized source.")

        observed_at = _parse_time(record.get("observed_at"))
        if observed_at is None:
            add("OBSERVED_AT_INVALID", "error", rid, "observed_at must be an ISO-8601 timestamp with timezone.")
        elif generated_at is not None and max_age is not None:
            age = (generated_at - observed_at).total_seconds()
            if age < 0:
                add("OBSERVATION_FROM_FUTURE", "error", rid, "observed_at is later than generated_at.")
            elif age > max_age:
                add("EVIDENCE_STALE", "warning", rid, "Record exceeds disclosure_profile.max_age_seconds.")

        payload = record.get("payload")
        if not isinstance(payload, dict):
            add("PAYLOAD_INVALID", "error", rid, "payload must be a JSON object.")
            continue

        disallowed = sorted(set(payload) - allowed_fields)
        if disallowed:
            add("DISCLOSURE_FIELD_LEAK", "error", rid, "Payload contains fields outside the declared disclosure profile: " + ", ".join(disallowed))

        supplied_hash = record.get("payload_sha256")
        actual_hash = payload_sha256(payload)
        if not isinstance(supplied_hash, str) or supplied_hash.lower() != actual_hash:
            add("PAYLOAD_HASH_MISMATCH", "error", rid, "payload_sha256 does not match the canonical payload hash.")

    for missing in sorted(set(expected) - present):
        add("EXPECTED_RECORD_MISSING", "error", missing, "Expected record is absent from the package.")

    sequence_values = [x[0] for x in sequences]
    if len(sequence_values) != len(set(sequence_values)):
        add("SEQUENCE_DUPLICATE", "error", "", "Each record must have a unique sequence number.")

    if sequences and sequence_values != sorted(sequence_values):
        add("RECORDS_REORDERED", "error", "", "Records are not ordered by ascending sequence.")

    findings.sort(key=lambda item: (
        item["severity"] != "error",
        item["code"],
        item["record_id"],
        item["detail"],
    ))
    status = "fail" if any(x["severity"] == "error" for x in findings) else "pass"
    return {"status": status, "findings": findings}


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate an exported evidence package JSON file.")
    parser.add_argument("package", help="Path to the evidence package JSON file")
    args = parser.parse_args()

    try:
        package = json.loads(Path(args.package).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "fail", "error": str(exc)}, ensure_ascii=False, indent=2))
        return 2

    result = validate_package(package)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "pass" else 1


if __name__ == "__main__":
    sys.exit(main())
