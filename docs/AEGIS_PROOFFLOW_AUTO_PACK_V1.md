# AEGIS ProofFlow Auto-Pack v1 — Internal Candidate View

Date: 2027-01-01  
Status: Implemented in Supabase; private/read-only; not a customer deliverable.

## Purpose

Provide a deterministic, hash-addressed evidence candidate for each observed on-chain event, without mutating source rows or representing observed transfer value as revenue or profit.

## Database object

- Schema: `aegis_private`
- View: `v_proofflow_pack_candidates`
- Source: `public.aegis_onchain_events`
- Window: positive observed USD value, event timestamp within the latest 24 hours.
- Hash: SHA-256 over canonical JSONB text using the already-installed `pgcrypto` extension (`extensions.digest`).
- Stable evidence key: `aegis:<chain_key>:<event_id>`.

## Included fields

The view exposes event ID, chain, event type, transaction hash, block number, log index, token symbol/address, amount, observed transfer value, price, event and insertion timestamps, age, ingestion source, valuation source and valuation timestamp, quality booleans, quality status, verification level, interpretation limit, canonical payload and SHA-256 digest.

Wallet and counterparty addresses are deliberately excluded.

## Quality semantics

A row is labelled `reviewable_internal_precheck` only when transaction hash, block number, positive price, ingestion source, valuation source and valuation timestamp are present and the event is not older than 60 minutes.

Other rows are held as incomplete or stale. This is an internal completeness/freshness precheck only. It is not independent chain verification, price attestation, audit opinion, fraud finding, proof of ownership, or proof of profit. External RPC/explorer checks and a documented valuation methodology are still required before any customer-facing claim.

All value fields mean observed transfer value, not revenue, profit, expected return or recoverable assets.

## Security and operational guardrails

- View is in the non-exposed `aegis_private` schema.
- `security_invoker=true`.
- SELECT revoked from PUBLIC, anon and authenticated; SELECT granted to service_role.
- No source table rows were inserted, updated or deleted.
- No cron jobs, pollers, archive workers, storage objects or source schemas were changed.
- No customer export, external delivery, email, transaction, or payment was initiated.

## Validation snapshot

At implementation time:
- 292 candidate rows in the rolling 24-hour view.
- 292 rows passed the internal precheck; 0 held back.
- 0 missing hashes; 292 distinct SHA-256 payload hashes.
- All hashes matched the expected `sha256:<64 lowercase hex>` format.
- anon schema usage/select: false/false.
- authenticated schema usage/select: false/false.
- service_role view SELECT: true.
- Chain poller job 36 remained active on `*/5 * * * *`.
- Cold archive job 47 remained active on `* * * * *`.

Counts are a time-bound validation snapshot and will change as the rolling window moves.

## Next release gates

1. Independently query each supported chain RPC/explorer and verify tx hash, block number, chain identity and event semantics.
2. Validate price provenance, timestamp alignment, token decimals and valuation methodology.
3. Produce a deterministic export artifact with manifest, schema version, generated-at timestamp and checksum.
4. Add tamper-evident storage and a restore/readback test.
5. Run a privacy/security review before any customer-specific export.
6. Obtain explicit approval before external delivery or commercial claims.
