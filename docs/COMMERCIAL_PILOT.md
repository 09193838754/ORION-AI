# AEGIS ProofFlow — Paid DAO Treasury Evidence Pilot

**Product status:** early-stage, supervised MVP; not a hosted service or independent audit.  
**Initial network:** Arbitrum One (chain ID 42161).  
**Operating mode:** read-only; no wallet custody, signing, transaction submission, bridging, or asset movement.

## Customer problem

DAO finance and operations teams may keep governance/payment authorizations and transaction receipts in separate exports. Manual comparison can leave duplicates, amount mismatches, missing receipts, and unexplained transfers buried in spreadsheets.

AEGIS ProofFlow creates a structured exception workpaper from customer-supplied records. It supports a human reviewer; it does not replace an accountant, auditor, multisig process, or governance decision.

## Fixed-scope pilot

For one reporting period and one agreed network (initially Arbitrum One), the pilot covers:

- Up to 100 sanitized authorization rows.
- Up to 100 sanitized receipt rows.
- Customer-provided CSV or JSON exports using an agreed field map.

**Deliverables**
1. JSON reconciliation report with deterministic matching results and counts.
2. Markdown reviewer workpaper with matched items and exceptions.
3. Human-review queue for duplicates, mismatches, missing receipts, and orphan receipts.
4. SHA-256 fingerprints for generated reports and supplied input files.
5. Optional on-chain ERC-20 receipt check, only if separately agreed and tested for the selected EVM network/RPC.

## Customer input format

Authorization CSV columns:
`authorization_id,tx_hash,chain_id,token_address,recipient,amount_raw`

Receipt CSV columns:
`tx_hash,chain_id,token_address,recipient,amount_raw,block_number,success`

Raw integer token amounts are required. The exact field mapping is agreed before processing.

## Evidence limitations

- `VERIFIED` means supplied fields match under deterministic rules; it does not prove that governance approval was legitimate.
- `UNKNOWN` means no receipt row was supplied; it is not proof of non-payment.
- An orphan receipt is a review exception, not proof of misconduct.
- An on-chain ERC-20 match confirms only the specified event in the returned RPC receipt; it does not establish payer identity, authorization, or legal entitlement.
- Native-asset transfers and internal calls are not evaluated by the current ERC-20 verifier.
- This is not a financial-statement audit, assurance opinion, legal/tax advice, security certification, or fraud determination.

## Workflow

1. **Fit check:** agree period, network, row limits, columns, and acceptance criteria.
2. **Synthetic demonstration:** inspect a sample generated from fictional records; no client data needed.
3. **Written scope:** agree fee, USDC network, data handling, retention, delivery window, and review contact.
4. **Sanitized input:** customer removes personal data, secrets, private keys, seed phrases, passwords, and signing credentials.
5. **Supervised processing:** run the agreed read-only reconciliation and any separately scoped receipt check.
6. **Delivery and review:** customer receives workpapers and reviews exceptions. Additional scope is separately agreed.

## Commercial terms

This is intended as a **paid, fixed-scope pilot**. The fee is quoted after the fit check and recorded in writing before client data is accepted. Payment is requested in **USDC on a mutually agreed supported network**. No price is represented as approved or market-validated in this document. Payment instructions are provided only after the scope and quote are accepted.

No work on customer data begins until scope, fee, payment, and data-handling terms are agreed in writing. The pilot is manually supervised; no 24/7 availability or delivery SLA is offered.

## What the pilot does not include

- Hosted SaaS, continuous 24/7 monitoring, autonomous remediation, or guaranteed uptime.
- Wallet access, custody, signing, transaction submission, bridging, or asset movement.
- An audit opinion, legal/accounting/tax advice, fraud determination, or guarantee of savings.
- Processing of secrets or unnecessary personal data.

## Next step

A prospective customer can request a synthetic demonstration and a short scope check. A fixed-fee quote follows only if the workflow and data format fit the current product boundary.

**Demo and source:** https://github.com/09193838754/ORION-AI


## Browser demonstration
A static browser-local demonstration is available in [product/index.html](../product/index.html). It processes selected files in the browser tab and generates JSON, Markdown, and SHA-256 input fingerprints. The page has no upload endpoint or RPC call. Use synthetic data only in the public demo; it is not a secure client intake portal. See [browser demo guide](../product/README.md).
