# AEGIS Revenue Engine v1 — Proof-to-Pilot Loop

Status: design specification committed for implementation; not yet a running autonomous service.
Date: 2026-12-25

## 1. Commercial thesis

Do not compete head-on with full crypto accounting suites. Sell a narrow, verifiable evidence layer that helps DAO treasury operators and crypto accounting firms connect:
- an authorization / governance reference,
- a Safe multisig execution,
- the public chain receipt and token transfer log,
- an exception list for items that cannot be confirmed.

Initial scope is deliberately limited to Arbitrum One + Safe. The output is an evidence workpaper, not accounting advice, tax advice, an audit opinion, proof of legal authorization, or a security certification.

## 2. The differentiator: Proof-to-Pilot Loop

The loop has five stages:

1. **Discover** — OmniScan finds public, open Web3 bounty/grant and ecosystem work leads. Every result remains UNVERIFIED_LEAD until checked against the sponsor's official source.
2. **Qualify** — rank only by evidence completeness, freshness, explicit reward terms, eligibility clarity, and delivery feasibility. Never rank by promised profit.
3. **Prove** — ProofFlow maps a sanitized authorization CSV to Safe transaction hashes and independent Arbitrum receipts. Statuses: VERIFIED, PARTIAL, AMBIGUOUS, UNKNOWN, NOT_EVALUABLE. UNKNOWN is not proof of non-payment.
4. **Package** — export a dated report, reproducible source references, exception queue, assumptions, and limitations. A human reviewer approves the final client copy.
5. **Convert** — offer a fixed-scope paid pilot; only after acceptance, agree scope, price, deliverables, data handling, and permitted crypto payment method in writing. No wallet custody, signing, or transaction execution.

The commercial wedge is the exception queue: instead of selling another generic dashboard, sell the reduction of manual evidence chasing and the traceability of each reported conclusion.

## 3. First customer profile

Priority order:
1. DAO / foundation treasury teams using Safe on Arbitrum.
2. Crypto accounting and reconciliation firms that serve DAOs and Web3 entities.
3. Grant program operators who need evidence that disbursements match approved records.

Initial design-partner offer:
- one public Safe;
- up to 50 recent transactions;
- one sanitized authorization CSV;
- one evidence report plus unresolved-exceptions list;
- no private keys, seed phrases, wallet signatures, write permissions, or custody;
- no sensitive client files until a secure intake and retention policy is implemented.

## 4. Revenue model

Start with a human-reviewed, fixed-scope pilot (not an unproven SaaS subscription). Quote only after confirming the Safe, data quality, transaction count, chain, and deliverable. Then test:
- recurring monthly evidence close for the same treasury;
- firm/team licence or API access only after repeated demand and reliability evidence.

Do not publish an invented price. Track proposal value separately from signed contract value and received funds. A customer is counted only after written acceptance; revenue only after payment is confirmed.

## 5. Opportunity and lead scoring

For each prospect or bounty, store:
- official source URL and checked-at timestamp;
- organization identity and contact source;
- fit to current Arbitrum + Safe scope;
- stated need and evidence of that need;
- buyer role / procurement path if public;
- eligibility and geographic restrictions;
- estimated delivery effort and blockers;
- status: DISCOVERED, VERIFIED, CONTACT_DRAFTED, CONTACTED, REPLIED, PILOT_SCOPED, WON, LOST;
- revenue: NONE, PROPOSED, CONTRACTED, RECEIVED.

Never convert a GitHub issue, website contact page, draft email, or grant listing into a customer or revenue claim.

## 6. Reliability gates before automation

Before any recurring or external-facing production use:
- fix and test request-body limits and bounded concurrency in safe_activity endpoint;
- test malformed input, oversized body, upstream timeout, missing RPC data, duplicate rows, and mismatched token/recipient/amount;
- add a real shared rate limiter / abuse control supported by the deployment platform (do not use a process-local counter as a serverless rate limiter);
- define privacy, retention, deletion, and client consent for uploaded data;
- add monitoring for source failures, stale data, and job completion;
- add a human approval gate before reports are sent externally;
- keep all wallet operations read-only; never request secrets or signatures.

## 7. Operating truth and constraints

- The current OmniScan scanner searches public GitHub issues only; it does not scan every chain, airdrop, DeFi protocol, or all bounty platforms.
- The current GitHub Actions workflow contains a six-hour schedule, but Actions availability is not confirmed. No continuous monitoring claim is allowed until real successful scheduled runs and artifacts are observed.
- Floot daily build quota is currently exhausted; app source changes and tests are blocked until the reset shown by Floot.
- No verified paying customer or revenue is currently recorded.
- Do not create a token, trade, deposit capital, pay for infrastructure, send outreach, submit grant applications, or move funds automatically.
- Payment method, jurisdiction, sanctions/export controls, and counterparty eligibility must be checked before accepting a crypto payment.

## 8. Success metrics

Operational:
- successful scan runs / scheduled runs;
- source error rate;
- percentage of leads verified against official sources;
- ProofFlow match rate and exception rate;
- test pass rate and report reproducibility.

Commercial:
- qualified prospects;
- replies;
- discovery calls;
- scoped pilots;
- signed pilots;
- received revenue (separately by asset/network and date);
- delivery hours per pilot and gross margin.

North-star metric: paid, successfully delivered evidence pilots with zero unsupported claims.

## 9. Next implementation sequence

1. Inspect and repair safe_activity endpoint concurrency helper; run tests and typecheck.
2. Add explicit opportunity records and customer pipeline statuses to OmniScan output.
3. Add official-source verification checklist and stale-lead expiry.
4. Build a no-secret, consent-based pilot intake (do not store client uploads until secure storage and retention controls exist).
5. Produce one independently checked public-Safe demo report.
6. Approach a small number of verified-fit accounting/DAO treasury partners with a tailored draft; do not send without owner approval.
7. Only after pilot feedback, expand chains or introduce paid recurring plans.
