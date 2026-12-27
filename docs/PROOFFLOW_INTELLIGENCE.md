# AEGIS ProofFlow Intelligence v0.2

## What changed
An explainable decision-support layer now wraps the ProofFlow reconciliation engine. A dependency-free loader accepts sanitized CSV exports or JSON arrays with canonical field names. It creates a prioritized exception queue, detects receipt hashes that have no matching authorization row, summarizes input coverage, and gives a reason plus a suggested human review action for each exception.

## Run
```bash
python intelligence.py --authorizations examples/demo_authorizations.csv --receipts examples/demo_receipts.csv --out proofflow-intelligence.json
python -m unittest discover -s tests -p "test_*.py"
```

The files under `examples/` are synthetic fixtures only. Their transaction hashes and addresses are invented and must never be treated as on-chain evidence.\n\n## Decision logic
- VERIFIED: supplied authorization and receipt fields match under the existing ProofFlow rules.
- PARTIAL / AMBIGUOUS / UNKNOWN / NOT_EVALUABLE: retained as exceptions.
- ORPHAN_RECEIPT: a supplied receipt hash has no matching authorization hash.
- Triage scores are deterministic review priorities, not fraud scores or probabilities.

## Safety and evidence limits
- Read-only; no wallet, private key, signing, transaction, RPC, or explorer access.
- Inputs are supplied sanitized CSV or JSON; no live chain verification or continuous monitoring.
- A receipt without an authorization may have an innocent explanation; it is not proof of misconduct.
- A VERIFIED match is not proof that governance approval was valid.
- No audit opinion, legal conclusion, or accounting advice.

## Commercial hypothesis
The initial sellable unit is a fixed-scope treasury evidence review: ingest sanitized authorization and receipt exports, produce a reproducible reconciliation workpaper, and hand unresolved exceptions to a human reviewer. Customer demand and willingness to pay remain unvalidated.
