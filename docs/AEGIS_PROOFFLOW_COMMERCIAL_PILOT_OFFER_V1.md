# AEGIS ProofFlow — Commercial Pilot Offer v1

Status: commercial offer design / discussion draft. Not a signed proposal, customer commitment, or production service.
Prepared: 2027-01-01
Product owner: AEGIS

## One-line value proposition

AEGIS ProofFlow helps DAO grant and treasury teams reconcile approved funding milestones and payout records against public on-chain transaction evidence, then produces a traceable exception report for human review.

## Buyer and problem

Primary buyer hypotheses:
- DAO / foundation grant operations
- Public-goods funding program managers
- Web3 finance, treasury and accounting service providers

Pain addressed: reviewers often need to compare approved amounts, recipient/payout records and transaction receipts across spreadsheets, explorers and governance documents. ProofFlow aims to reduce manual evidence assembly and make missing, partial, duplicate or unmatched records visible.

These are target hypotheses, not confirmed customer needs.

## Initial paid pilot — bounded scope

Indicative discussion price: **USD 2,400** (the same non-binding figure already mentioned in Gitcoin correspondence).

Before a statement of work, buyer and AEGIS must agree:
- one EVM network;
- one treasury, grant or distribution contract / program;
- one defined historical period;
- up to 100 supplied authorizations/payout records and associated public transaction receipts;
- data format and minimum required fields;
- acceptance criteria and delivery date.

The exact scope, schedule and price remain subject to technical feasibility, compliance review, data quality and a mutually signed statement of work. No work starts before written agreement.

## Deliverables

1. Reconciliation register (CSV/JSON): source record ID, expected amount/reference, candidate tx hash, chain/block/time and match status.
2. Exception register: unmatched, partial, duplicate, stale or insufficient-evidence items, each with a reason.
3. Evidence brief (PDF/Markdown): method, coverage, limitations, key findings and human-review queue.
4. Integrity manifest: SHA-256 checksums for the delivered files and schema/version metadata.
5. Handover call or written walkthrough, if included in the agreed SOW.

## Match labels

- MATCHED_CANDIDATE: fields align under agreed matching rules; not a legal or audit conclusion.
- PARTIAL: some but not all required evidence aligns.
- UNMATCHED: no acceptable candidate found in the supplied scope.
- UNKNOWN: available data is insufficient.
- DUPLICATE_CANDIDATE: multiple records appear to refer to the same payment/receipt.

A match label is not a fraud allegation and does not prove recipient identity or beneficial ownership.

## Evidence and verification levels

- Internal precheck: completeness, freshness, source metadata and deterministic payload hash.
- Independent chain check: RPC/explorer corroboration of chain, transaction, block and event fields. This is a separate release gate and must be completed for each supported network before the result is described as independently chain-checked.
- Valuation check: price source, timestamp, token decimals and valuation method must be documented. USD transfer values are not revenue, profit or recoverable assets.

The current Auto-Pack view is an internal candidate feed. It is not yet a customer-ready export and its current internal precheck must not be marketed as independent verification.

## Explicit exclusions

- No custody, wallet connection, private keys, signing or broadcasting transactions.
- No investment, trading, token-price or yield recommendation.
- No formal financial-statement audit, legal opinion, fraud determination, sanctions clearance or guarantee of completeness.
- No private data collection unless separately agreed, minimized and lawfully handled.
- No promise of 24/7 monitoring or a hosted SaaS service at this stage.

## Commercial and compliance gates

Before any paid engagement:
1. Confirm the contracting entity, beneficial ownership, jurisdictions and applicable sanctions/KYC/KYB/AML obligations.
2. Confirm that the customer, service, payment route and receiving wallet are lawful for all parties. Crypto settlement is not a way to bypass sanctions, KYC or other legal restrictions.
3. Agree the exact accepted asset/network, invoice, exchange-rate treatment, fees and refund terms in writing; do not request or receive funds until cleared.
4. Sign an SOW defining scope, data handling, delivery, acceptance and liability limits.
5. Use only customer-authorized public or supplied records; redact unnecessary personal/wallet data in customer outputs.

## Current proof points (as of 2027-01-01)

- Supabase has private, read-only evidence views and a SHA-256 candidate-pack view.
- Latest validation snapshot: 292 rows passed internal completeness/freshness precheck and had distinct SHA-256 payload hashes. This is a moving 24-hour snapshot, not an audit result.
- One synthetic reconciliation exercise previously produced 1 VERIFIED, 1 PARTIAL, 1 UNKNOWN and 1 ORPHAN_RECEIPT; it was synthetic, not a live customer case.
- A historical Optimism/Hedgey research case study exists in GitHub.
- Gitcoin support replied with a pointer to its governance forum. This is a routing response only; no buyer, procurement owner, budget or contract is verified.
- An inquiry was sent to Optimism's general contact. No reply or buyer intent is verified.

## Sales stages

identified -> qualified (need, buyer and procurement route verified) -> evaluation (scope and data access agreed) -> proposal (SOW issued) -> customer (signed SOW and lawful payment arrangement) -> delivery accepted -> revenue recognized.

Never move an account to customer/won based only on a support reply or forum post.

## Next execution steps

1. Publish a carefully scoped, non-promotional discussion post in the Gitcoin governance forum only after owner approval.
2. Identify one named operational buyer and verify their role through public sources.
3. Offer a discovery call and sample report using synthetic data, clearly labelled.
4. Convert only a confirmed need into a written SOW.
5. Complete independent RPC/explorer validation and a privacy/security review before customer delivery.
