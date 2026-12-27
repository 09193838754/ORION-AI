# AEGIS ProofFlow — Telegraph Stablecoin Mission Fit

**Reviewed:** 2026-12-27  
**Target workspace:** Telegraph Bounties issue #190 — Mission 02 Stablecoin  
**Status:** engineering fit note only. No claim, MCP request, Miner registration, evaluation upload, customer outreach, or prize submission has been made.

## Decision

The closest fit is the Stablecoin mission's post-settlement expense/treasury reconciliation workflow, not a generic sanctions or pre-transfer screening service.

The existing ProofFlow code compares a customer's supplied payment authorizations with supplied transaction receipt rows. It can classify exact matches, mismatches, duplicates and missing receipt evidence, and produce a reproducible evidence fingerprint. It is read-only and currently offline.

## Differentiation and competition

Issue #190 already records Praman Desk as a live pre-payment stablecoin spend/settlement gate, ChainSight as an existing provider serving many stablecoin-related intelligence families, and other contributors working on evaluator material.

Therefore AEGIS must not claim to be the first stablecoin treasury tool, a live provider, or a sanctions-screening service. Its narrow distinction is after-the-fact reconciliation of approved disbursements against receipt evidence, including orphan receipt hashes and explicit UNKNOWN states.

This may complement a pre-payment gate; it does not replace one.

## Mapping to the mission

| Mission need | Current AEGIS support | Gap |
|---|---|---|
| Reconcile agent expenses / treasury payments | CSV/JSON reconciliation engine | Needs real, sanitized sample and independent validation |
| Tie payment to transaction evidence | Exact tx hash + chain/token/recipient/amount matching | Receipt provenance and authorization source must be independently captured |
| Flag missing/conflicting evidence | UNKNOWN / PARTIAL / AMBIGUOUS / orphan receipt triage | Need source timestamps and freshness metadata |
| Show spend and fees per settlement | Raw token amount is matched | Gas/fee calculation and cost accounting not implemented |
| Real Telegraph usage | None | Telegraph MCP not connected; no authentic paid request evidence |
| Live on-chain result | None | No RPC/Explorer/Safe/governance source adapter |

## Smallest commercially useful deliverable

A human-reviewed report for one DAO reporting period:
1. Customer supplies sanitized authorization and receipt CSV exports.
2. AEGIS validates the schema and matches records.
3. Reviewer checks exceptions against the customer's approved source records.
4. Customer receives reconciliation JSON and a concise exception register.

The deliverable must clearly state its source records and limitations. A receipt alone does not prove that a transfer was authorized; a missing receipt row does not prove non-payment.

## Required tests before showing a prospect

- Exact match with a successful receipt.
- Amount, token, recipient and chain mismatch.
- Duplicate authorization and duplicate receipt hash.
- Missing receipt (UNKNOWN, not non-payment).
- Failed receipt.
- Orphan receipt with no supplied authorization.
- CSV boolean normalization and malformed-input rejection.
- Repeatable output hash for identical inputs.

## Entry and payment reality

Telegraph Season II Part 2 runs 17 Dec 2026–1 Jan 2027 and has competitive prizes. Issue #190 explicitly says it has no standalone GitHub payout. A GitHub /claim or /approve does not create a payment commitment. Main-track entries require meaningful Telegraph MCP use and independently testable evidence. Do not claim or submit until these requirements can genuinely be met.

## Next actions

1. Run and preserve the unit-test result.
2. Obtain a real, authorized, sanitized sample from a willing operator or a verifiable public evidence source.
3. Add source provenance and timestamps; only then evaluate whether a live read-only adapter is justified.
4. Verify current canonical Telegraph Intents and schemas before attempting any integration.
5. Seek a paid manual pilot directly with a qualified treasury operator; no outreach without owner authorization.

## Guardrails

No custody, keys, signing, transfers, sanctions determinations, audit opinion, fraud guarantee, 24/7 monitoring, paid infrastructure, external contact, public submission, merge or deployment is included.
