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


---


# AEGIS Signal-to-Contract Engine v1 — Customer acquisition design

**Status:** Design specification; no outreach sent and no customer claimed  
**Date:** 2027-01-01  
**Product:** AEGIS ProofFlow  
**Operating principle:** Find a buyer when a verifiable operational event creates a reason to buy, not by blasting generic cold email.

## The invention: Evidence-to-Need Radar (ENR)

A signal-driven customer acquisition loop that converts public evidence of a buyer's current need into a small, ranked, human-reviewed sales queue.

### 1. Detect buying signals, not just company names

Monitor public, attributable sources for events that imply a reconciliation or accountability workload:

- New grant rounds, funding announcements, and payout schedules.
- DAO treasury proposals, approved budgets, and milestone-based disbursements.
- Public post-mortems, disputed payouts, missing-receipt discussions, and reporting obligations.
- Requests for proposals, provider calls, vendor onboarding, and ecosystem partner programs.
- New governance/finance/operations roles mentioning treasury, grants, controls, compliance, or reporting.
- Large or recurring public disbursement programs where the operator publishes recipient and transaction data.

Each signal must retain source URL, capture time, exact quote or structured fact, affected organization, and a short reason it indicates a possible ProofFlow use case. A signal is not proof of buying intent.

### 2. Build an evidence graph

Link:
`Organization -> Program -> Funding/Proposal -> Payout/Milestone -> Public evidence -> Operational pain -> Buyer role`

Keep entities and source observations separate. Store competing or stale claims rather than overwriting them. Every inferred edge carries confidence and its supporting source IDs.

### 3. Rank by timing and product fit

Score each organization 0–100 using explicit, reviewable weights:

- 30: direct operational signal (RFP, provider call, active payout/milestone workflow).
- 25: recurring grant/treasury disbursement workload.
- 20: public evidence is available and can be reconciled read-only.
- 15: reachable budget owner / program operator identified through public or permitted business data.
- 10: timing signal is recent (recency decay applied).

Hard exclusions: no identifiable operator, no evidence source, legal/geographic restriction, sanctions concern, or signal older than the configured freshness window. A score ranks research priority; it is not a probability of sale.

### 4. Offer a tiny paid diagnostic, not a giant platform

Entry product: **ProofFlow Evidence Sprint**.

- One program, one network, one contract or payout dataset.
- Up to 25–100 authorization/payout rows, depending on data quality.
- Read-only reconciliation, exceptions register, provenance manifest, reproducible hashes, and a short decision brief.
- Fixed scope, fixed acceptance criteria, written price quote, and no promise of audit certification.
- Buyer supplies authorization records; public chain observations are independently checked before any “verified” claim.

The sprint makes the first purchase small and creates a clear acceptance event before a larger subscription or recurring monitoring proposal.

### 5. Contact the moment, with a three-line proof-led note

Only after human review:
1. State the public signal and cite its source.
2. Explain the exact reconciliation question AEGIS can test.
3. Offer a small, bounded evidence sprint and ask who owns the workflow.

No fabricated familiarity, no generic mass mail, no unverified claims, and no automated sending. Follow-ups stop on reply, opt-out, bounce, or legal restriction.

### 6. Learning loop

Track funnel stages separately:
`signal -> researched -> qualified -> approved -> contacted -> replied -> discovery -> pilot proposed -> accepted -> paid`

A stage changes only when evidence exists. Replies and objections update the message and fit model; they do not silently rewrite facts. Weekly review measures:
- signal-to-qualified rate,
- qualified-to-reply rate,
- reply-to-discovery rate,
- discovery-to-paid-pilot rate,
- time to first paid pilot,
- delivery cost and gross margin.

Do not optimize for email volume or opens. Optimize for accepted paid diagnostics and successful delivery.

## Initial ideal customer profiles

**Primary:** DAO foundations, grant programs, ecosystem funds, and public-goods funding operators with recurring on-chain disbursements and milestone reporting.

**Secondary:** Web3 foundations and protocols that publish treasury proposals and payout records.

**Channel partners:** Web3 accounting, compliance, assurance, grant-management, and ecosystem service firms that can refer or white-label evidence workpapers.

**Not first targets:** major centralized exchanges, generic crypto media, staffing agencies, and large consultancies without a specific buyer signal.

## First 14-day zero-infrastructure pilot

- Days 1–2: select 3 ecosystems and map their official grants/treasury/procurement sources.
- Days 3–5: capture 20 public signals with URLs and dates; discard unsubstantiated leads.
- Days 6–7: qualify 8 organizations and identify the program/operations owner role.
- Days 8–10: prepare 3 tailored evidence briefs using public data only.
- Days 11–14: request human approval for up to 3 highly specific outreach messages; send only after approval.
- Success threshold: at least 3 qualified discovery conversations or one accepted paid diagnostic. These are targets, not achieved results.

## Data and compliance guardrails

- Use public sources and properly licensed business data; respect website terms, rate limits, privacy rules, sanctions, export controls, and applicable marketing/anti-spam laws.
- Do not scrape private communities, bypass access controls, infer sensitive personal attributes, or use personal emails without a lawful basis.
- Do not enrich contacts with paid credits or create Apollo records without explicit approval.
- Never send an email, publish a forum post, sign a contract, or accept funds autonomously.
- No customer, partnership, pipeline value, or revenue is claimed until independently evidenced.

## Immediate next action

Run a bounded source scan for 20 dated signals across three grant/treasury ecosystems, then present the top 8 qualified accounts with source evidence and a draft one-to-one note for approval. No outreach is part of this phase.



## First signal scan — 2027-01-01 (research leads, not confirmed buyers)

This initial scan found a more actionable wedge than a generic list of crypto companies: operators with current, milestone-based funding and public reporting surfaces.

| Candidate | Dated public signal | ProofFlow relevance | Qualification status |
|---|---|---|---|
| Canton Foundation Development Fund | Its official 2026–2028 roadmap publishes 28 RFP areas for Sep 2026–Sep 2027 and describes a development fund distributing grants to open-source teams. | Potential partner / ecosystem operator for evidence workpapers and grant-delivery traceability. The published RFPs are primarily technical, so this is not yet a direct ProofFlow procurement need. | Research lead; buyer and procurement route unverified. |
| Filecoin Public Goods Funding (ProPGF) | A Dec 2026 sector review reports eight R&D RFPs open on a rolling basis from 20 Nov 2026, with milestone payments after KYC. | Strong structural fit: RFP intake, milestone delivery, and staged payments create a need for transparent evidence trails. | Research lead; confirm details and vendor intake on official ProPGF channels before outreach. |
| Stellar Development Foundation / Stellar Community Fund | A Dec 2026 review reports SCF #46 awards announced 18 Dec 2026 and builder funding evolving in 2027, with milestone-based tranches. | Potential fit for post-award milestone evidence and payout workpapers. | Watchlist; no active procurement signal verified. |
| Starknet Foundation | A Dec 2026 review reports Seed and Growth grant routes open, with milestone-linked awards. | Potential fit for recipient/milestone reconciliation. | Watchlist; no buyer or vendor need verified. |

**Source links**
- Canton Foundation official roadmap: https://github.com/canton-foundation/canton-dev-fund/blob/main/2026-2028-strategic-roadmap.md
- Filecoin ProPGF RFP announcement (reported source): https://filpgf.io/blog/filecoin-r-and-d-funding-is-open-eight-requests-for-proposals/
- Dated cross-program status review (23 Dec 2026): https://thearch.consulting/en/crypto-grants-2026/

**Important exclusion update:** Do not treat old Gitcoin Grants, Optimism Grants Council, Arbitrum DAO Grant Program, or Aave Grants DAO listings as active buyer signals. The Dec 2026 review reports these routes closed, paused, or transformed. Re-check official channels before any approach.

**Apollo discovery limitation:** The connected Apollo Free plan denies access to its AI prospecting endpoint. Its free company lookup returned mostly broad crypto/technology brands rather than verified grant-program operators. No paid credits were used, no Apollo records were created, and no contacts were enriched.

**Next qualifying test:** Verify whether Canton or Filecoin has an explicit supplier/provider intake route or an operational owner who will accept a small evidence diagnostic. Until that is verified, these remain research leads—not customers or sales opportunities.
