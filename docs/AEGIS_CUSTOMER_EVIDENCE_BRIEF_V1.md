# AEGIS Customer Evidence Brief v1

## Purpose
Provide a read-only, evidence-led aggregation for internal ProofFlow review and prospective customer workpapers. This is not an audit opinion, fraud finding, revenue statement, or investment recommendation.

## Database objects
- `aegis_private.v_onchain_evidence_shadow_feed`: filters valued on-chain events from the preceding 24 hours and classifies evidence freshness/completeness.
- `aegis_private.v_customer_evidence_brief`: aggregates the shadow feed by UTC day and chain.

## Guardrails
- Both views are in the private schema and are not granted to `anon` or `authenticated`.
- Both use `security_invoker = true`.
- Original event rows are not modified or deleted.
- Observed transfer value is not revenue, profit, recoverable funds, or expected return.
- No wallet signing, custody, transfer, trading, or external customer delivery is performed by these views.
- Evidence requires independent verification of chain, transaction, token/native-asset context, price source, and timestamps before any client-facing claim.

## Validation snapshot
On 2026-12-31, the customer brief view returned four chain/day aggregation rows. The sample included 219 observed events in total across Ethereum, BSC, Base, and Polygon, with 219 classified as reviewable by the current freshness/completeness rules. These counts describe the available sample only and do not establish completeness of chain coverage or economic opportunity.

## Next validation gates
1. Validate chain-specific transaction hashes and block references against independent RPC/explorer sources.
2. Validate price provenance and asset decimals; do not treat native transfer valuation as realized revenue.
3. Add deterministic evidence-pack identifiers and immutable export hashes.
4. Perform archive completion and restore testing before any retention deletion.
5. Obtain approval before any public release or external customer delivery.
