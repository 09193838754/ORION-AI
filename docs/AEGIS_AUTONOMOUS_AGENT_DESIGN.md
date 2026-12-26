# AEGIS Autonomous Evidence & Revenue Agent
## Design specification — Arbitrum + Safe only

**Status:** Design specification only. This document does not claim that the agent is implemented, deployed, continuously running, or earning revenue.

## Product objective
Turn AEGIS into a read-only, evidence-first workflow that can discover public Arbitrum Safe treasury activity, prepare verifiable evidence reports, qualify potential customers, and maintain a sales pipeline for the Safe Evidence Report – Pilot ($750 USDC).

The first commercial product remains deliberately narrow:
- One Safe on Arbitrum per pilot; up to 50 recent executed transactions.
- Match against a customer-provided CSV of grants/payments.
- Each row is MATCHED, UNMATCHED, or UNKNOWN, with transaction hash and Arbiscan link.
- Executive summary, methodology, limitations, and unresolved items.
- No wallet connection, private keys, signatures, custody, transaction submission, or trading.

## Agent architecture

### 1. Orchestrator
A deterministic state machine schedules and coordinates jobs. An LLM may summarize evidence and draft text, but must never decide transaction truth, invent missing fields, or bypass validation.
Job states: QUEUED -> FETCHING -> NORMALIZING -> MATCHING -> QA -> REPORT_READY. Failures move to RETRY_WAIT (bounded retries) or NEEDS_REVIEW. No silent success.

### 2. Arbitrum Safe data collector
- Use the official Safe Transaction Service for Arbitrum.
- Fetch at most 50 recent executed transactions for a configured public Safe address.
- Store retrieval timestamp, endpoint, pagination details, raw response checksum, and source URL.
- Validate chain, Safe address, transaction hash, execution status, and duplicate hashes.
- Retry transient errors with backoff; stop on schema changes or repeated failures.
- Read-only. Never ask for signing or wallet credentials.

### 3. Evidence normalizer
Convert source records into a stable internal schema: chain_id, safe_address, safe_tx_hash, execution_date, operation/type, recipient, asset, raw_amount, decimals, display_amount, source_endpoint, explorer_url, retrieved_at, field_confidence, missing_fields.
Unknown values remain null and are shown as UNKNOWN; never infer a recipient or token amount from an ambiguous event.

### 4. CSV reconciliation engine
- Accept only customer-supplied payment/grant CSVs for a paid pilot.
- Normalize dates, addresses, token symbols, and amounts without overwriting original values.
- Match using explicit rules: exact transaction hash first; otherwise recipient + asset + amount within a documented date tolerance.
- Every fuzzy match is a candidate requiring review, not an automatic MATCHED result.
- Record rule_id, matched source row, confidence reason, and exceptions.
- Never label a transfer as a grant/payment solely because a public transaction exists.

### 5. Evidence QA gate
A report cannot become REPORT_READY unless every displayed hash resolves to the expected Arbitrum transaction; totals reconcile or exclusions are explained; duplicate detection passes; every match has traceable source rows and rule identifiers; unknowns and limitations are visible; and tests pass with a generation timestamp.
If any check fails, set NEEDS_REVIEW; do not publish.

### 6. Report builder
Generate an executive summary, scope and methodology, transaction evidence table, MATCHED / UNMATCHED / UNKNOWN breakdown, exceptions and limitation register, source links, and generated-at timestamp.
A public-wallet sample must be labelled activity sample only — not reconciled against grant records. It must not be presented as a completed customer audit.

### 7. Customer discovery and CRM
- Discover organizations only from public, attributable sources (official DAO websites, governance forums, public Safe references).
- Store organization, source URL, relevance rationale, public contact route, last checked date, and confidence.
- Deduplicate leads and suppress unverifiable or irrelevant leads.
- Draft a tailored outreach message and proposed pilot scope.
- Human approval is mandatory before sending any email, form, DM, proposal, quote, or contract.
- A customer is counted only after explicit acceptance and verified receipt of payment by the user. No payment custody or transfer by AEGIS.

### 8. Scheduler and operations
Target cadence after deployment: every 6 hours refresh configured public Safe activity and lead sources; daily run data-quality checks, deduplicate leads, and refresh pipeline metrics; on demand generate a sample or customer report.
Alert only on actionable failures, new qualified leads, report-ready status, or verified payment evidence.
GitHub Actions can provide scheduled execution only if repository/account Actions are enabled and a successful scheduled run is observed. A cron expression in a workflow is not proof of continuous operation. GitHub Actions is periodic execution, not a guaranteed always-on daemon.

## Core data tables
- safe_targets: chain, Safe address, label, active flag, last_success_at.
- fetch_runs: run_id, status, timestamps, endpoint, response checksum, error.
- transactions: canonical transaction evidence and source provenance.
- customer_files: file metadata, checksum, upload timestamp, scope.
- reconciliation_rows: source row, candidate transaction, status, rule, reviewer.
- reports: report_id, version, status, artifact checksum, generated_at.
- leads: organization, source, relevance rationale, contact route, status.
- outreach_drafts: lead_id, draft, approval status, sent_at (only after authorized sending).
- payments: expected amount, asset, network, user-verified receipt status, evidence reference.

## Operating controls
- Public-chain data only until a customer supplies records.
- No private keys, seed phrases, OTPs, wallet signatures, or custody.
- No autonomous transfers, trading, token purchases, or paid API/service subscriptions.
- No outbound communication without explicit user approval for the specific message and recipient.
- No fabricated clients, matches, revenue, uptime, or test results.
- Secrets (if later required) belong in repository secrets; never commit them or print them in logs.
- Keep changes on a feature branch; do not merge or deploy without explicit approval.
- Retain source provenance and immutable run logs; redact customer personal data where possible.

## Success metrics
Operational: fetch success rate, schema-error count, duplicate rate, source coverage, report QA pass rate.
Commercial: qualified leads, approved drafts, replies, meetings, pilot proposals, accepted pilots.
Revenue: count revenue only when the user confirms receipt; distinguish expected, pending, and received USDC.
Do not optimize for raw lead volume. Optimize for evidence quality and qualified conversations.

## Implementation sequence
1. Establish read-only Arbitrum Safe collector and fixture-based tests.
2. Produce a real 20-transaction public activity sample with explicit non-reconciliation disclaimer.
3. Add normalization, provenance, and report QA.
4. Add customer CSV reconciliation and reviewer workflow.
5. Add lead discovery and draft-only CRM.
6. Add scheduled GitHub Actions; verify actual successful scheduled runs before claiming automation.
7. Add approved outbound integrations only after explicit user authorization and provider permissions.

## Release gate
The agent is not commercially ready until the sample contains verified source records, all tests pass, a reviewer can reproduce the evidence, and limitations are clearly stated. It is not revenue-generating until a customer accepts the pilot and payment is actually received.