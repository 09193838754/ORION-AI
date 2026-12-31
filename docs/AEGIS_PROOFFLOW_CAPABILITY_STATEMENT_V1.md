# AEGIS ProofFlow — Provider Capability Statement v1

**Prepared:** 2027-01-01  
**Status:** Early-stage service capability; evaluation draft  
**Product:** AEGIS ProofFlow — Grant & Treasury Reconciliation

## What we do

AEGIS ProofFlow is a read-only evidence workflow for comparing supplied grant, milestone, authorization and payout records with publicly observable blockchain transaction evidence. It organizes the evidence and highlights exceptions for a human reviewer.

It is designed for DAO foundations, grant operators, public-goods programs and Web3 finance/treasury teams that need a reproducible workpaper rather than another dashboard of unexplained token movements.

## Pilot scope

A first pilot can be bounded to:
- one EVM network;
- one treasury, grant or distribution contract/program;
- one agreed historical period;
- up to 100 supplied authorization or payout records and associated public transaction receipts;
- agreed source fields, matching rules and acceptance criteria.

Final scope, timing and price require technical feasibility, compliance review and a mutually signed statement of work. The previously discussed USD 2,400 figure is indicative only and is not a binding quote.

## Deliverables

1. CSV/JSON reconciliation register with source record ID, expected amount/reference, candidate transaction hash, chain/block/time and match status.
2. Exception register for unmatched, partial, duplicate, stale or insufficient-evidence records.
3. Evidence brief describing method, coverage, assumptions, limitations and human-review queue.
4. SHA-256 integrity manifest and schema/version metadata.
5. Handover notes or walkthrough if included in the agreed statement of work.

## Evidence labels

- `MATCHED_CANDIDATE`: agreed fields appear to align; not an audit or legal conclusion.
- `PARTIAL`: some required evidence aligns, but the record is incomplete.
- `UNMATCHED`: no acceptable candidate was found within the defined scope.
- `UNKNOWN`: available evidence is insufficient.
- `DUPLICATE_CANDIDATE`: multiple records may refer to the same payment/receipt.

These labels do not establish fraud, recipient identity, beneficial ownership, authorization validity or financial-statement accuracy.

## Current maturity and proof boundaries

- Private Supabase evidence views and a SHA-256 candidate-pack view have been implemented.
- The latest recorded validation snapshot was an internal completeness/freshness precheck. It is not independent chain verification.
- One synthetic reconciliation exercise exists; it is not a live customer engagement.
- A historical Optimism/Hedgey research case study is available in the public research repository.
- The service is not represented as a production SaaS, formal audit, continuous 24/7 monitoring service or independently verified multi-chain product.

Before customer delivery, each relevant chain transaction must be independently corroborated through RPC/explorer sources; valuation provenance, token decimals and timestamps must be documented; and privacy/security review must be completed.

## Security and exclusions

AEGIS ProofFlow does not take custody of assets, connect to customer wallets, request private keys, sign or broadcast transactions, trade, provide investment/yield recommendations, issue audit/legal opinions, determine fraud, or provide sanctions clearance.

Only customer-authorized public or supplied records are used. Unnecessary personal and wallet data should be minimized in customer-facing outputs.

## Commercial and compliance gates

Before work or payment:
1. Verify contracting parties, beneficial ownership, jurisdictions and applicable KYC/KYB/AML/sanctions requirements.
2. Confirm the service and payment route are lawful for all parties. Crypto payment is not a way to bypass legal restrictions.
3. Agree the accepted asset/network, invoice, fees, exchange-rate treatment and refund terms in writing.
4. Sign an SOW defining scope, data handling, delivery, acceptance and liability.
5. Do not request or receive funds until compliance and contract gates are cleared.

## Requested evaluation

We seek feedback on whether this narrowly scoped evidence-reconciliation work is useful, who owns provider sourcing or grant operations, and what current application/evaluation route applies. No existing Gitcoin relationship, endorsement, procurement interest or contract is claimed.
