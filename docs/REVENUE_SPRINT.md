# AEGIS ProofFlow — First-Revenue Sprint

**Reviewed:** 2026-12-27  
**Development branch:** `feature/proofflow-evidence-mvp`  
**Status:** planning note; no customer contacted, no submission made, no prize or payment earned.

## Objective

Obtain the first legitimate paid pilot for AEGIS ProofFlow without paid infrastructure, custody, wallet access, transaction signing, or live trading.

## Offer to test

A fixed-scope, read-only DAO treasury evidence reconciliation:
- One reporting period and one network (initially Arbitrum One).
- Up to 100 authorization rows and 100 transaction-receipt rows.
- Customer supplies sanitized CSV exports.
- Deliver a reconciliation JSON plus a concise exception report.
- Flag exact matches, mismatches, duplicates, missing evidence, and orphan receipts.
- Never describe a missing receipt as proof that a payment did not happen.

**Pilot price hypothesis:** 49 USDC. This is an experiment, not a validated market rate, offer acceptance, contract, or existing revenue. Review a sanitized sample and agree scope and payment terms before starting paid work.

## First-customer route

Prioritize a small DAO, multisig operator, grants programme, or independent treasury/reporting provider that already exports payment authorizations and receipts. Sell the manual report first; do not promise a SaaS, 24/7 monitoring, automatic on-chain verification, audit opinion, or fraud guarantee.

Suggested funnel:
1. Find a public treasury report or governance payment workflow with a clear reconciliation need.
2. Confirm a public contact channel and whether external vendors are accepted.
3. Offer a no-key, no-custody sample review using synthetic data or a sanitized sample supplied voluntarily.
4. Quote the fixed pilot only after the data format and scope are confirmed.
5. Deliver the report and ask for permission to publish an anonymized case study.

No prospect is considered a customer until they accept a scope. No revenue is counted until a payment is actually received and independently evidenced.

## Public opportunity signals (checked 2026-12-27)

### Telegraph Hackathon — Season II Part 2
- Official period: 17 Dec 2026 through 1 Jan 2027, 23:59 UTC.
- Total pool: $3,000; relevant categories include Evaluator Adapters ($250 × 3) and Evaluation Pool Material ($200 × 3).
- Stablecoin/treasury mission is thematically close to ProofFlow.
- This is a competitive prize, not a guaranteed bounty or a customer contract.
- The mission GitHub issue says there is no standalone payout for claiming the issue. Existing submissions already include an invoice/ledger reconciliation provider and an evaluation adapter, so a duplicate wrapper or copied dataset is unlikely to qualify.
- Official rules require meaningful Telegraph MCP use, reproducible requests/results, independent testing, failure cases, and final entry through the official form. This workspace has not yet installed or used Telegraph MCP; no qualifying submission can be claimed.
- Before investing effort, confirm eligibility, identity checks, tax and payout method in the official prize-payment terms. These details are not yet verified for this project.

### Market evidence, not customer leads
- Parallel DAO approved a $1,500 annual Octav treasury-tracking subscription for three wallets and recurring reports. This validates that some DAOs pay for treasury visibility, but Octav is the selected incumbent; Parallel DAO is not an AEGIS prospect or contract.
- Star Atlas DAO approved a process to publish a dashboard RFP. The live RFP and its open status have not been verified; do not treat it as an available contract.
- GnosisDAO's January 2026 treasury RFP is expired and outside the current MVP's scope.

## Current product boundaries

- `proofflow.py`: deterministic matching of supplied authorization and receipt records.
- `ingest.py`: CSV/JSON input with required-column checks.
- `intelligence.py`: explainable exception triage and orphan-receipt detection.
- Synthetic example CSVs are not real chain evidence.
- No RPC/Explorer/Safe integration, no live monitoring, no customer portal, no external security review.
- GitHub Actions workflow exists, but no workflow run is recorded yet; tests must not be described as passing until a run is observed.

## Immediate blockers

1. Run the existing unit suite and retain the CI run URL and result.
2. Add a read-only source adapter only after validating the exact authorization source and public receipt source; a transaction receipt alone does not prove governance authorization.
3. Verify Telegraph MCP installation, exact canonical Intent schemas, entrant eligibility and payout terms before attempting the competitive challenge.
4. Identify a real prospect with a public, appropriate contact channel. Do not send outreach without owner approval.

## Guardrails

No paid service, cloud hosting, domain purchase, wallet connection, private key, seed phrase, signature, transaction, customer outreach, public claim, bounty submission, merge, or deployment is authorized by this plan.
