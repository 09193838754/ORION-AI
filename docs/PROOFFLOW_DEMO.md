# AEGIS ProofFlow — 5-minute synthetic demo

**Purpose:** show the bounded reconciliation workflow to a prospective DAO treasury operator.
**Data:** entirely synthetic. These rows are not from a real DAO, wallet, transaction, or customer.
**Network scope:** Arbitrum One (chain ID 42161). No RPC or explorer is queried.

## Run

From the repository root with Python 3.10+:

```bash
python intelligence.py --authorizations examples/proofflow_authorizations.csv --receipts examples/proofflow_receipts.csv --out proofflow-demo.json
```

Open `proofflow-demo.json` and review `reconciliation_counts` and `triage_queue`.

## Expected interpretation

- One exact supplied-field match should be `VERIFIED`.
- One amount mismatch should be `PARTIAL`.
- One authorization without a supplied receipt should be `UNKNOWN`.
- One receipt without a matching authorization should appear as `ORPHAN_RECEIPT` in the review queue.

These are rule outcomes on synthetic input, not fraud findings. `VERIFIED` does not prove that a governance authorization was legitimate; `UNKNOWN` does not prove non-payment; and an orphan receipt is not proof of unauthorized spending.

## Pilot offer

For a real, bounded pilot, a DAO supplies sanitized exports for one reporting period (up to 100 authorization rows and 100 receipt rows). AEGIS returns the reconciliation JSON and a human-readable exception summary. The introductory **49 USDC is only a price hypothesis**, subject to sample review and written scope agreement; it is not a validated rate or an existing order.

No wallet connection, signing, custody, transaction submission, live monitoring, independent chain verification, audit opinion, or guarantee is included. Never send seed phrases, private keys, passwords, or personal data.

## Conversion step

A prospect should first confirm that this exact reconciliation problem exists in their workflow and provide a small, sanitized sample. Only then agree the scope, delivery date, and payment method in writing. Do not represent the synthetic demo as customer evidence or claim a customer until payment is actually confirmed.
