# AEGIS — Blockchain Opportunity Radar + ProofFlow

AEGIS is a small, read-only toolkit with two distinct capabilities. It is an early-stage MVP, not a production blockchain network or a 24/7 hosted service.

## 1. OmniScan — public opportunity research

OmniScan searches public bounty/grant feeds (Immunefi and RFPsear.ch) plus GitHub issues for blockchain/Web3 bounty, grant, bug-bounty, audit-contest, retroactive-grant and hackathon opportunities. It deduplicates leads, filters closed issues, extracts only explicitly stated rewards, and ranks evidence quality and freshness.

Run:
```bash
python scanner.py --out reports
```

A lead is not proof of funding, eligibility, or payment. Verify the sponsor, official terms, deadline, acceptance criteria, eligibility, and payout method before doing work. Coverage is public GitHub issue data; it does not scan every chain, airdrop, or DeFi protocol.

## 2. ProofFlow — DAO payment evidence reconciliation

ProofFlow compares sanitized, operator-supplied authorization and receipt exports. It flags exact matches, mismatches, duplicates, missing receipts, and receipts without a matching authorization. The triage layer is deterministic and explainable.

Create a complete JSON + Markdown report package:
```bash
python proofflow_release.py \
  --authorizations examples/proofflow_authorizations.csv \
  --receipts examples/proofflow_receipts.csv \
  --out-dir aegis-proof-package
```

The output directory contains:
- `report.json` — machine-readable reconciliation and review queue.
- `report.md` — customer-readable workpaper with outcome counts, exceptions, source-file hashes, and limitations.
- `SHA256SUMS.txt` — checksums for the two report files.

Run the full test suite:
```bash
python -m py_compile scanner.py proofflow.py intelligence.py ingest.py proofflow_release.py
python -m unittest discover -s tests -v
```

## ProofFlow input format

Authorization CSV columns:
`authorization_id,tx_hash,chain_id,token_address,recipient,amount_raw`

Receipt CSV columns:
`tx_hash,chain_id,token_address,recipient,amount_raw,block_number,success`

JSON inputs must be arrays of objects with the same fields. Use raw integer token amounts. Receipt success accepts true/false booleans or unambiguous true/false strings.

## Safety and evidence limits

- Read-only. No wallet connection, custody, signing, transaction submission, bridging, or asset movement.
- No RPC or explorer retrieval is performed; supplied receipt data is not independently verified by this MVP.
- VERIFIED means only that supplied fields agree under deterministic comparison rules. It does not prove that governance approval was legitimate.
- UNKNOWN is not proof of non-payment. ORPHAN_RECEIPT is an exception for human review, not proof of misconduct.
- Triage scores are review priorities, not fraud probabilities.
- Not an audit opinion, legal/accounting/tax advice, security certification, or fraud guarantee.
- Use synthetic/public or sanitized data only. Never provide private keys, seed phrases, passwords, or personal data.

## Commercial pilot boundary

A first evaluation can cover one reporting period, one network (initially Arbitrum One, chain ID 42161), and up to 100 authorization and 100 receipt rows. Customer supplies sanitized exports; AEGIS returns the report package. Scope, data handling, delivery, price, and payment method must be agreed in writing before real client data is processed. No customer, contract, or revenue is claimed unless independently confirmed.

## Current release status

- Development branch: `feature/proofflow-evidence-mvp`
- The package generator and test coverage are in this branch.
- GitHub Actions status must be checked in the Actions tab; a committed workflow is not evidence that CI passed.
- No live-chain connector, hosted customer portal, independent security review, or 24/7 monitoring is claimed.


## 3. Guardian — safe health supervisor

The Guardian runner compiles the modules, runs the unit tests, refreshes the bounded multi-source public opportunity scan, and writes a timestamped health report. It reports `HEALTHY`, `DEGRADED`, or `FAIL`; source/API errors mark the scanner check as degraded even when the process exits with code zero. GitHub search quota exhaustion stops remaining queries immediately. In Google Colab, an optional `GITHUB_TOKEN` may be supplied through Colab Secrets (never hard-code it). Guardian does not rewrite source code, merge, deploy, contact prospects, or access wallets.

The GitHub workflow has an hourly schedule, but scheduled runs depend on GitHub Actions and the repository default branch. The Colab notebook is manually launched and is not a 24/7 service; free sessions may disconnect.

See [Guardian operating model](docs/GUARDIAN_OPERATING_MODEL.md).
