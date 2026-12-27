# AEGIS ProofFlow — Operator Quick Guide

## Current release gate

This candidate is an early-stage, supervised MVP. **Do not process customer data, quote a fee, or accept a paid pilot until PR #14 passes CI, the live read-only RPC smoke test is completed, and the manual security/privacy review is signed off.**

Track the gate: https://github.com/09193838754/ORION-AI/issues/15
Candidate PR: https://github.com/09193838754/ORION-AI/pull/14

## Safe synthetic demonstration

Use only the repository's fictional sample files:

- `examples/proofflow_authorizations.csv`
- `examples/proofflow_receipts.csv`

From the repository root, run:

```bash
python -m py_compile scanner.py proofflow.py intelligence.py ingest.py proofflow_release.py rpc_verifier.py rpc_dual_verifier.py guardian.py
python -m unittest discover -s tests -v
python proofflow_release.py --authorizations examples/proofflow_authorizations.csv --receipts examples/proofflow_receipts.csv --out-dir aegis-proof-package
```

Expected package files: `report.json`, `report.md`, and `SHA256SUMS.txt`. Review the report manually; a generated checksum fingerprints bytes but does not prove source authenticity.

## Interpretation rules

- `VERIFIED`: supplied authorization and receipt fields match the deterministic rules. This does not prove the governance authorization was legitimate.
- `PARTIAL`: a receipt exists but one or more required fields differ or are invalid.
- `AMBIGUOUS`: duplicate authorization or receipt references prevent a unique match.
- `UNKNOWN`: no receipt row was supplied; this is not proof of non-payment.
- `NOT_EVALUABLE`: a required transaction hash is missing; human review is required.
- Triage priority is not a fraud probability or finding.

## Data handling

- Use synthetic data for demos.
- Never accept seed phrases, private keys, passwords, signing credentials, or wallet access.
- Before any future pilot, require written approval of scope, accepted file schema, retention/deletion method, fee, payment network, and delivery window.
- Ask the customer to remove personal and unnecessary confidential data.
- Keep the workflow read-only. Do not sign, submit, bridge, or move assets.

## Operating limits

- The CSV reconciliation stage does not itself query a blockchain.
- The separate RPC verifier checks a limited ERC-20 receipt path; it does not cover native transfers or internal calls.
- Two RPC URLs do not establish independent operators or independent consensus.
- Colab sessions are manually launched and are not a 24/7 service.
- This tool is not an audit opinion, legal/accounting/tax advice, security certification, or fraud determination.
