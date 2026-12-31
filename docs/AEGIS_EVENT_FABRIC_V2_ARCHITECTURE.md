# AEGIS Event Fabric v2 — High-throughput redesign (Architecture Decision Record)

**Status:** Proposed; isolated implementation branch only  
**Date:** 2027-01-01  
**Branch:** `feat/aegis-event-fabric-v2`  
**Scope:** AEGIS ProofFlow / Settlement Truth Layer  
**Safety:** This design is read-only. It does not sign, broadcast, custody, or move assets.

## Executive decision

Rebuild the performance-critical ingestion and normalization path as a small **Rust + Tokio event fabric**, while retaining Python for explainable reconciliation and report generation and PostgreSQL/Supabase as the durable system of record.

This is an evolutionary replacement, not a risky big-bang rewrite. Existing services, tables, inputs, and customer workflows remain untouched until the new path passes shadow-mode parity tests.

## What changes

1. **Rust async ingestion kernel:** Tokio tasks and bounded channels handle concurrent source polling/subscriptions, parsing, normalization, and validation. Bounded queues enforce backpressure instead of allowing memory growth under bursts.
2. **Canonical event envelope:** every observation is normalized to a versioned, chain-agnostic schema with source identity, observed/finalized state, block position, payload digest, and provenance.
3. **Deterministic identity + idempotency:** derive a stable event key from chain, transaction, log/index position, and event type. Duplicate delivery becomes a no-op; conflicting observations are retained as competing evidence rather than silently overwritten.
4. **Reorg-aware evidence ledger:** observations are append-only. Confirmation/finality transitions are explicit; orphaned/replaced chain observations remain auditable.
5. **Batch persistence:** write normalized batches through a single persistence boundary to PostgreSQL. Use bounded batch size, retry with jitter, and a dead-letter quarantine for malformed records. No unbounded retry loops.
6. **Python decision layer:** keep the current deterministic ProofFlow reconciliation and customer report logic behind a stable JSON interface. AI may summarize evidence, but cannot change reconciliation facts or verdicts.
7. **Proof bundles:** each run emits canonical JSON, source manifest, SHA-256 digests, software/schema versions, and a machine-readable exception queue.

## Runtime topology

```text
RPC / Explorer / CSV / Webhook adapters
                |
        Rust Tokio source tasks
                |
    bounded channels + backpressure
                |
   validate -> normalize -> deduplicate
                |
     append-only observation ledger
                |
       batch writer / retry / DLQ
                |
       PostgreSQL (Supabase)
                |
      Python ProofFlow engine
                |
 JSON + Markdown + SHA-256 workpaper
                |
        Human approval / delivery
```

## Technology choices and rationale

| Layer | Choice | Reason |
|---|---|---|
| Hot path | Rust stable + Tokio | Memory safety, low-overhead async I/O, predictable concurrency |
| Queueing | Tokio bounded mpsc channels | Backpressure without requiring paid Kafka/Redis infrastructure |
| Contract | JSON Schema 2020-12, versioned | Language-neutral interface and compatibility checks |
| Durable store | Existing PostgreSQL/Supabase | Avoid new infrastructure and preserve current records |
| Reconciliation | Existing Python deterministic engine | Preserve known business rules and minimize migration risk |
| Integrity | SHA-256 + canonical JSON | Reproducible fingerprints; explicitly not proof of source truth |
| Observability | Structured logs + counters + health snapshots | Diagnose lag, drops, retries, source disagreement |

Kafka/Redis and distributed microservices are deliberately **not** introduced in v2. They add operational cost and failure modes before throughput measurements justify them.

## Canonical event lifecycle

`RECEIVED -> VALIDATED -> NORMALIZED -> PERSISTED -> RECONCILED`

For chain observations, finality is a separate dimension:
`PENDING -> CONFIRMED -> FINALIZED`, with `REORGED` as an auditable terminal observation state.

Never equate an RPC response, explorer page, or matching transfer fields with independent verification. Provider identity and independence must be established separately.

## Reliability invariants

- No source record is deleted or silently overwritten by a newer observation.
- Same idempotency key + same digest is a duplicate; same key + different digest is a conflict requiring review.
- Every accepted record carries source, retrieval time, schema version, and payload digest.
- Every queue is bounded; overload is visible as lag/rejection, never hidden memory growth.
- Retry policy is finite and observable; poison records enter quarantine.
- A database outage must not cause false success. Persisted status is reported only after commit acknowledgement.
- Reconciliation is deterministic for identical inputs and versioned rules.
- No private keys, seed phrases, signing credentials, or unnecessary personal data enter the pipeline.

## Migration plan (no production cutover yet)

**Phase 0 — Contract (this branch):** schema, architecture decision, compatibility rules, threat model, benchmark plan.

**Phase 1 — Rust adapter prototype:** read-only ingestion from one fixture/source; no database writes. Unit/property tests for parsing, canonicalization, idempotency, and malformed input.

**Phase 2 — Shadow mode:** compare Rust-normalized output with the existing Python path on the same sanitized fixtures and sampled public observations. Write only to an isolated shadow table after approval.

**Phase 3 — Measured pilot:** one EVM network and one contract. Test reorg handling, source disagreement, restart recovery, rate limits, and bounded memory.

**Phase 4 — Controlled cutover:** only after parity, independent verification, security review, load tests, backup/restore test, and explicit owner approval. Keep rollback path.

## Performance gates (targets, not achieved results)

- Establish baseline first; publish hardware, source mix, payload size, and concurrency with every benchmark.
- Target at least 5x throughput versus the measured Python ingestion baseline on the same workload before claiming a speedup.
- p95 normalization latency target below 10 ms per event in an isolated local benchmark (excluding network and database latency).
- Sustained-load test for 30 minutes with bounded memory and zero silent data loss.
- Duplicate replay test: zero duplicate persisted canonical events.
- Fault test: restart during writes, transient DB outage, malformed payloads, and simulated chain reorg.
- Do not advertise any target as achieved until raw benchmark output and test artifacts are committed.

## Security and commercial boundary

- All source adapters are read-only.
- Secrets are injected at runtime and never committed to Git.
- Customer datasets are tenant-scoped; access control and retention are required before production use.
- AEGIS reports observed evidence and exceptions; it does not certify governance legitimacy, prove fraud, or provide an audit opinion.
- No customer-facing claim of real-time monitoring, independent verification, or production readiness until independently tested.

## Definition of done

- Schema validates fixtures and rejects invalid envelopes.
- Rust and Python produce equivalent normalized records for the parity corpus.
- Idempotency, conflict retention, reorg state, bounded queues, retry limits, and restart recovery pass tests.
- Benchmark report demonstrates measured performance and zero silent loss.
- Security review and restore test pass.
- Existing production tables and current workflows remain unchanged until approved.

## Immediate next engineering action

Implement Phase 1 as an isolated Rust crate under `engine/event-fabric/`, starting with fixture ingestion and canonical envelope validation. Do not connect it to production Supabase or external RPCs in the prototype.
