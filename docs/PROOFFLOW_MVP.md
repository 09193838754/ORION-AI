# AEGIS ProofFlow MVP — Arbitrum One Treasury Evidence

Status: prototype implementation on feature branch; not deployed and not production-ready.

## What this MVP does

ProofFlow deterministically matches sanitized, operator-supplied authorization rows against separately supplied receipt rows using the exact transaction hash. It checks chain ID, token address, recipient, raw amount, block number, and receipt success. Each result receives a SHA-256 evidence fingerprint.

Statuses:
- VERIFIED: all supplied fields agree and the supplied receipt is marked successful on chain ID 42161.
- PARTIAL: a receipt is supplied but one or more required fields disagree or are invalid.
- AMBIGUOUS: duplicate authorization or receipt hashes prevent a unique match.
- UNKNOWN: no receipt row was supplied. This is not proof of non-payment.
- NOT_EVALUABLE: required transaction hash is missing.

## Input format

Both inputs are JSON arrays. Example authorization:

```json
[{
  "authorization_id": "GOV-001",
  "tx_hash": "0x...",
  "chain_id": "42161",
  "token_address": "0x...",
  "recipient": "0x...",
  "amount_raw": "1000000"
}]
```

Example receipt:

```json
[{
  "tx_hash": "0x...",
  "chain_id": "42161",
  "token_address": "0x...",
  "recipient": "0x...",
  "amount_raw": "1000000",
  "block_number": 123456,
  "success": true
}]
```

Run:

```bash
python proofflow.py --authorizations authorizations.json --receipts receipts.json --out report.json
python -m unittest discover -s tests -v
```

## Critical limitations

- No RPC, explorer, Safe API, or governance forum is queried by this MVP.
- Receipt rows must be independently exported and checked by a human before use.
- The evidence fingerprint proves only that the report record has a reproducible hash; it does not prove source authenticity or immutability.
- A matching transaction does not establish that the governance proposal was valid, that the signer acted correctly, or that the expenditure was legally authorized.
- This is not an audit opinion, accounting advice, tax advice, or security certification.
- Do not upload confidential client records. Use synthetic or public data until consent, secure intake, retention, and deletion controls exist.
- No wallet connection, signing, transaction submission, custody, token, or payment automation is included.

## Commercial validation hypothesis

Offer a small human-reviewed evidence pilot to DAO treasury teams and crypto accounting firms: one public Arbitrum One Safe, up to 50 transactions, a match summary, and an exception queue. Quote only after confirming scope and data quality. Count revenue only after payment is actually received and confirmed.

This prototype is a technical foundation, not proof of customer demand, production reliability, or revenue.
