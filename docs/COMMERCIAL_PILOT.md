# AEGIS ProofFlow — Commercial Pilot Offer (Draft)

**Status:** pilot offer draft; not yet sold, independently audited, or deployed as a hosted service.  
**Last reviewed:** 2026-12-27

## Customer problem
DAO treasury operators and multisig reviewers may need to compare governance/payment authorization exports with transaction receipt exports, then explain exceptions to delegates and stakeholders.

## Narrow first offer
A fixed-scope, read-only evidence reconciliation pilot:
- One DAO / treasury reporting period.
- One supported network initially: Arbitrum One (chain ID 42161).
- Up to 100 authorization rows and 100 receipt rows.
- Customer supplies sanitized CSV files with the documented column names.
- AEGIS returns a machine-readable reconciliation JSON and a human-readable exception summary.
- Each exception includes a status, reason, and suggested human review step.

**Introductory price hypothesis:** 49 USDC for the first bounded pilot, subject to reviewing a sample export and agreeing the scope. This is a proposed test price, not a validated market rate or an existing contract. No work starts and no payment is requested until scope and a valid receiving method are agreed with the customer.

## Customer data format
Authorization CSV columns:
`authorization_id,tx_hash,chain_id,token_address,recipient,amount_raw`

Receipt CSV columns:
`tx_hash,chain_id,token_address,recipient,amount_raw,block_number,success`

Use raw integer token amounts, not rounded display values. Customer should remove names, emails, personal data, and unrelated wallet information. Never send seed phrases, private keys, passwords, or signing requests.

## What the pilot does not include
- No custody, wallet connection, signing, transaction submission, bridging, or asset movement.
- No autonomous live-chain monitoring or 24/7 service.
- No independent RPC/explorer receipt retrieval in this MVP; the pilot compares customer-supplied records.
- No legal, accounting, financial-statement, or audit opinion.
- No guarantee of fraud detection or completeness.
- No customer data should be described as "on-chain verified" unless a separate evidence source is actually retrieved and recorded.

## Evidence statuses
- VERIFIED: supplied authorization and receipt fields match under the engine's rules; not proof that governance approval was legitimate.
- PARTIAL: one or more fields differ or the receipt is not confirmed successful.
- AMBIGUOUS: duplicate source rows prevent a unique match.
- UNKNOWN: no receipt row was supplied; not proof of non-payment.
- NOT_EVALUABLE: required transaction reference is missing.
- ORPHAN_RECEIPT: receipt supplied without a matching authorization row; requires human investigation and is not proof of misconduct.

## Prospect research — not customers or open contracts
1. **Parallel DAO (verified market-spend reference, not a prospect lead):** its proposal dated October 13, 2026 records a $1,500 USDC annual Octav subscription for 3 treasury wallets, 12 monthly reports and 365 daily balance snapshots; the forum records approval on November 2, 2026. This proves an adjacent DAO reporting service has been purchased, but the incumbent is already selected and this is not an open AEGIS tender. Source: https://gov.parallel.best/t/pgp-46-l-renew-octav-for-dao-treasury-tracking/555
2. **GnosisDAO (historical demand signal, not an open opportunity):** its January 8, 2026 RFP sought qualified treasury-management providers and had a January 23 deadline (with possible extension to January 30). A discussion proposed independent reporting. This deadline has passed; the scope required extensive treasury execution, legal structure and 24/7 operations, so it is not suitable for this MVP. Source: https://forum.gnosis.io/t/gip-148-request-for-proposals-treasury-management-services-for-gnosis-dao/11957 Source: https://forum.gnosis.io/t/gip-148-request-for-proposals-treasury-management-services-for-gnosis-dao/11957
3. **Arbitrum DAO:** public monthly and quarterly treasury reports are listed on arbdata.com. This demonstrates an existing reporting workflow and possible ecosystem relevance, but no open procurement request for AEGIS was verified. Source: https://arbdata.com/reports
4. **Safe Ecosystem Foundation:** its Q3 2026 report describes Safe usage across 400+ chains and organizational treasury workflows. This is market context, not a buyer lead or RFP. Source: https://safefoundation.org/reports/q3-2026

## Go-to-market test
1. Prepare one synthetic demo report, clearly labelled as synthetic and not a real DAO audit.
2. Identify public treasury contributors or service providers who already publish reconciliation/reporting work.
3. Offer a small, bounded paid pilot only after the prospect confirms a real need and supplies a sanitized sample.
4. Record prospect status as researched / contacted / replied / pilot agreed / paid. Do not mark a prospect as a customer before payment is verified.

## Current readiness
- CSV/JSON ingestion and deterministic reconciliation code are in the development branch.
- Automated tests are written but not confirmed passing.
- No live-chain evidence connector, hosted customer portal, privacy/security review, customer, signed contract, or revenue is confirmed.
