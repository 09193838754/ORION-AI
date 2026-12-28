"""Safe, dependency-free CSV/JSON ingestion for ProofFlow evidence workpapers."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

AUTH_FIELDS = ("authorization_id", "tx_hash", "chain_id", "token_address", "recipient", "amount_raw")
RECEIPT_FIELDS = ("tx_hash", "chain_id", "token_address", "recipient", "amount_raw", "block_number", "success")
MAX_INPUT_BYTES = 10 * 1024 * 1024


def _unique_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    """Reject duplicate keys instead of silently accepting the last value."""
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_duplicate_rows(rows: list[dict[str, Any]], kind: str) -> None:
    seen: set[str] = set()
    for index, row in enumerate(rows, start=1):
        try:
            fingerprint = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"{kind} row {index} is not valid JSON data") from exc
        if fingerprint in seen:
            raise ValueError(f"{kind} row {index} duplicates an earlier row")
        seen.add(fingerprint)


def load_rows(path: str | Path, kind: str) -> list[dict[str, Any]]:
    """Load an array of JSON objects or CSV with canonical headers.

    Files are capped at 10 MiB. Empty files, malformed JSON, duplicate JSON
    keys, duplicate CSV headers, duplicate exact rows, and inconsistent row
    shapes are rejected before reconciliation. Empty arrays/header-only CSVs
    remain valid because a missing receipt set can be a meaningful input.
    """
    file_path = Path(path)
    if kind not in {"authorizations", "receipts"}:
        raise ValueError("kind must be authorizations or receipts")
    required = AUTH_FIELDS if kind == "authorizations" else RECEIPT_FIELDS

    try:
        size = file_path.stat().st_size
    except OSError as exc:
        raise ValueError(f"cannot access {kind} input file") from exc
    if size == 0:
        raise ValueError(f"{kind} input file is empty")
    if size > MAX_INPUT_BYTES:
        raise ValueError(f"{kind} input exceeds maximum size of {MAX_INPUT_BYTES} bytes")

    suffix = file_path.suffix.lower()
    try:
        if suffix == ".json":
            data = json.loads(
                file_path.read_text(encoding="utf-8"),
                object_pairs_hook=_unique_json_object,
            )
            if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
                raise ValueError(f"{kind} JSON must be an array of objects")
            rows = data
        elif suffix == ".csv":
            with file_path.open("r", encoding="utf-8-sig", newline="") as stream:
                reader = csv.DictReader(stream)
                if not reader.fieldnames:
                    raise ValueError(f"{kind} CSV is missing a header row")
                if len(reader.fieldnames) != len(set(reader.fieldnames)):
                    raise ValueError(f"{kind} CSV contains duplicate column headers")
                missing = [field for field in required if field not in reader.fieldnames]
                if missing:
                    raise ValueError(f"{kind} CSV missing required columns: {', '.join(missing)}")
                rows = list(reader)
        else:
            raise ValueError(f"unsupported file type for {kind}: use .csv or .json")
    except (json.JSONDecodeError, UnicodeDecodeError, csv.Error) as exc:
        raise ValueError(f"{kind} input is malformed or has invalid encoding") from exc

    for index, row in enumerate(rows, start=1):
        if None in row:
            raise ValueError(f"{kind} row {index} has more CSV values than header columns")
        missing_values = [field for field in required if field not in row or row[field] is None]
        if missing_values:
            raise ValueError(f"{kind} row {index} missing fields: {', '.join(missing_values)}")
        if kind == "receipts":
            raw = row.get("success")
            if isinstance(raw, bool):
                pass
            elif isinstance(raw, (int, float)) and raw in (0, 1):
                row["success"] = bool(raw)
            elif isinstance(raw, str):
                normalized = raw.strip().lower()
                if normalized in {"true", "1", "yes"}:
                    row["success"] = True
                elif normalized in {"false", "0", "no"}:
                    row["success"] = False
                else:
                    raise ValueError(f"receipts row {index}: success must be true/false")
            else:
                raise ValueError(f"receipts row {index}: success must be a boolean or true/false string")

    _reject_duplicate_rows(rows, kind)
    return rows
