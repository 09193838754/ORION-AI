# AEGIS ProofFlow — Evaluation Brief

**Product status:** early-stage, read-only MVP in a development branch. This is an evaluation offer, not a claim of production deployment, independent audit, or existing customer engagement.

## The narrow problem

DAO and Web3 finance teams often need a reviewable link between an approved payment and the transaction record used to settle it. AEGIS ProofFlow compares two customer-supplied exports:

1. Authorization / governance-payment records.
2. Transaction receipt records.

It identifies exact matches, missing or inconsistent fields, duplicates, and receipts without a corresponding authorization so a human reviewer can investigate exceptions.

## Proposed evaluation

- One DAO or treasury reporting period.
- Arbitrum One only for the initial sample (chain ID 42161).
- Up to 100 authorization rows and 100 receipt rows.
- Customer supplies sanitized CSV or JSON exports.
- Output: reconciliation JSON plus a concise exception workpaper with status, reason, and suggested review action.
- Initial demonstration uses synthetic data. A real-data pilot starts only after the parties agree scope, data handling, and commercial terms in writing.

## Input fields

Authorization: `authorization_id, tx_hash, chain_id, token_address, recipient, amount_raw`

Receipt: `tx_hash, chain_id, token_address, recipient, amount_raw, block_number, success`

Use raw integer token amounts. Remove names, emails, personal data, and unrelated wallet information. Never provide private keys, seed phrases, passwords, or signing access.

## What the MVP does — and does not do

**Does:** deterministic comparison of supplied records; duplicate and exception triage; machine-readable output; reproducible fingerprints.

**Does not:** independently fetch or verify live blockchain state; connect to wallets or multisigs; sign or submit transactions; move or custody assets; run 24/7 monitoring; determine whether governance approval was legitimate; detect fraud with certainty; provide legal, accounting, tax, or audit opinions.

A `VERIFIED` status means only that the supplied fields match under the current comparison rules. It is not proof of governance legitimacy or independent on-chain verification.

## Evaluation success criteria

The evaluation is useful if the reviewer can:
- Reproduce the same result from the same input files.
- Trace each exception to the source rows and the exact comparison reason.
- Identify which items need human review without treating a software score as a fraud probability.
- Confirm that no private keys, signatures, or transaction permissions are required.

## Commercial next step

If the sample is useful, the parties can agree a fixed-scope paid pilot, fee, data-retention window, and payment method in writing before any customer data is processed. No price, delivery date, or service-level commitment is made by this brief.

## Security and handling

Use synthetic files for the first review. For a real pilot, share only the minimum sanitized exports through a mutually agreed secure channel. Do not send secrets or wallet credentials. Delete or return customer-provided files at the end of the agreed retention period.

## Current limitations

This MVP is not production-hosted and has no confirmed live-chain connector, customer portal, independent security review, or independently verified CI pass. All results must be reviewed by a qualified human.
