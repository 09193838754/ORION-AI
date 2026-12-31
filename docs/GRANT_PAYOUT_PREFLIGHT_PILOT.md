# AEGIS Grant Payout Preflight — Pilot Specification

## Purpose

Provide a read-only, deterministic second-person control before a grant or treasury payout is signed. Compare the approved payment instruction with the exact transaction fields prepared for execution.

This is a proposal for a narrowly scoped Arbitrum/EVM pilot. It is not a claim that Arbitrum has requested or funded the service.

## Evidence-led problem statement

On 13 March 2026, a fraudulent grant application titled "Ethereum MCP Dashboard" resulted in two proposed Safe transactions intended to transfer 35,000 USDC. No funds were disbursed. The Arbitrum DAO's published post-mortem says the incident was stopped by the existing manual milestone-review process and a second Safe signer cancelling the transactions.

Source: https://forum.arbitrum.foundation/t/arbitrum-d-a-o-grant-program-season-3-official-thread/28753?page=3

The Arbitrum Security Program proposal (13 August 2026) describes AI-assisted screening before human audits and quarterly transparency reporting. This is adjacent ecosystem activity and also means AEGIS must not position itself as a smart-contract auditor or as a replacement for existing security providers.

Source: https://forum.arbitrum.foundation/t/arbitrum-security-program/31207

## Proposed control

Inputs, captured from an approved proposal/milestone and a prepared transaction:
- chain ID;
- token contract address;
- recipient address;
- raw unsigned token amount.

The deterministic core returns one of:
- MATCH — all four fields match after EVM address case normalization and strict input validation;
- MISMATCH — at least one valid field differs;
- NOT_EVALUABLE — required data is absent or malformed.

A MISMATCH or NOT_EVALUABLE result must stop the automated preflight and require human investigation. MATCH is not authorization to pay.

## Human control and security boundaries

- Never holds private keys, seed phrases, signer credentials, or custody of funds.
- Never signs, broadcasts, queues, approves, or cancels a transaction.
- Never changes the approved payment instruction.
- Never overrides Safe signers, DAO policy, KYC/KYB, sanctions, or legal review.
- A human remains responsible for confirming proposal identity, milestone completion, recipient ownership, and final transaction approval.
- All outputs should include input fingerprints, source references, timestamp, comparator version, and reviewer identity.
- Do not claim fraud prevention or guaranteed detection; this is a narrow field-consistency control.

## Current implementation in this branch

The Rust core contains a deterministic EVM transfer comparator with:
- 20-byte EVM address syntax validation;
- non-zero chain ID validation;
- canonical unsigned integer amount validation (no signs, decimal points, leading zeroes, or zero payout);
- exact comparisons of chain ID, token, recipient, and raw amount;
- explicit MATCH / MISMATCH / NOT_EVALUABLE reason codes.

Unit tests are authored for exact match, chain/token/recipient/amount mismatch, malformed address, non-canonical amount, zero amount, missing fields, non-integer amount, and zero chain ID.

**Important:** these tests have not yet been executed in CI or Colab. This PR is draft and requires compilation, unit-test execution, Python binding smoke tests, and review before any pilot use.

## Out of scope

- Smart-contract audit, exploit discovery, AML investigation, sanctions screening, identity verification, and proof that a grant application is genuine.
- Reading proposal semantics or proving that the destination wallet belongs to the grantee.
- Parsing arbitrary Safe transactions or calldata; an adapter and independent tests are required before production.
- Solana or non-EVM address formats.
- Automatic payment execution or transaction signing.

## Pilot acceptance criteria

1. At least 30 reviewed historical or synthetic test cases, including all mismatch and malformed-input classes.
2. Independent reviewer confirms the source approval record and transaction fixture for every test.
3. No false MATCH in the test corpus.
4. Reproducible test report tied to a Git commit SHA.
5. Human review and explicit approval remain mandatory for every payment.
6. Legal, jurisdiction, KYC/KYB, data-protection, and procurement route reviewed before any commercial engagement.

## Commercial hypothesis — not validated

A DAO, foundation, grant operator, or multisig operations provider may pay for a lightweight pre-signing evidence and consistency report if it reduces manual reconciliation effort without taking custody or approval authority. No buyer, budget, open RFP, contract, or willingness to pay has been confirmed.
