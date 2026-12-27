"""Safe, dependency-free CSV/JSON ingestion for ProofFlow evidence workpapers."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

AUTH_FIELDS = ("authorization_id", "tx_hash", "chain_id", "token_address", "recipient", "amount_raw")
RECEIPT_FIELDS = ("tx_hash", "chain_id", "token_address", "recipient", "amount_raw", "block_number", "success")


def load_rows(path: str | Path, kind: str) -> list[dict[str, Any]]:
    """Load an array of JSON objects or a CSV with canonical column headers."""
    file_path = Path(path)
    if kind not in {"authorizations", "receipts"}:
        raise ValueError("kind must be authorizations or receipts")
    required = AUTH_FIELDS if kind == "authorizations" else RECEIPT_FIELDS
    suffix = file_path.suffix.lower()

    if suffix == ".json":
        data = json.loads(file_path.read_text(encoding="utf-8"))
        if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
            raise ValueError(f"{kind} JSON must be an array of objects")
        rows = data
    elif suffix == ".csv":
        with file_path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames:
                raise ValueError(f"{kind} CSV is missing a header row")
            missing = [field for field in required if field not in reader.fieldnames]
            if missing:
                raise ValueError(f"{kind} CSV missing required columns: {', '.join(missing)}")
            rows = list(reader)
    else:
        raise ValueError(f"unsupported file type for {kind}: use .csv or .json")

    for index, row in enumerate(rows, start=1):
        missing_values = [field for field in required if field not in row]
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
    return rows
