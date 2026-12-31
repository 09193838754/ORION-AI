# AEGIS Evidence Conformance MVP v0

**Status:** Prototype committed; automated tests not yet executed.  
**Mode:** Offline/read-only.  
**Canton integration:** None. Uses synthetic fixtures only.

## Purpose

Validate the structural integrity and disclosure conformance of an exported evidence package before a human reviewer shares or relies on it. This is deliberately narrower than payment settlement verification, transaction recovery, generic security monitoring, or financial reconciliation.

## Run

From the repository root:

    python evidence_conformance.py docs/samples/evidence-package-valid.synthetic.json
    python -m unittest discover -s tests -p "test_evidence_conformance.py" -v

The CLI prints a deterministic JSON result. Exit codes: 0 = no errors (warnings may remain), 1 = conformance errors, 2 = input/read/JSON error.

## Checks in v0

- Required expected record IDs are present.
- Record IDs are unique.
- Records are in ascending sequence order.
- Every record has a source reference and timezone-aware observation timestamp.
- Payload SHA-256 matches canonical JSON (UTF-8, sorted keys, compact separators).
- Payload fields are limited to the declared disclosure profile.
- Optional maximum evidence age is enforced as a warning.
- Findings are sorted deterministically.

## Input contract

Top-level fields: `generated_at`, `expected_record_ids`, `disclosure_profile`, `records`.

Each record contains `record_id`, `sequence`, `observed_at`, `source_ref`, `payload`, and `payload_sha256`.

The disclosure profile contains `allowed_fields` and optional `max_age_seconds`.

## Important limits

- This is not an audit, certification, fraud detector, Canton adapter, or independent verification.
- It cannot prove that an operator's source export is truthful or complete; it checks only the package against its declared inputs and profile.
- `source_ref` is a traceability pointer supplied by the package producer, not an authenticated source credential.
- The v0 field allowlist checks top-level payload keys only; it is not a full schema-aware recursive redaction engine.
- A stale record is a warning, not a hard failure, unless a future policy explicitly changes that behavior.
- Never feed private or regulated data into public CI. Use synthetic fixtures until an authorized participant provides a safe test export.

## Next acceptance gate

Run the dedicated unit tests and the repository's manual safe-health workflow. Then obtain Security SIG and operator feedback before claiming Canton fit or expanding the scope.
