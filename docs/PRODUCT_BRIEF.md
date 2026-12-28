# AEGIS ProofFlow — Product Brief

**Category:** DAO treasury evidence reconciliation and payment-verification workpapers  
**Status:** supervised early-stage MVP; paid pilot is not yet open pending release validation  
**Primary network for first pilot:** Arbitrum One (42161)

## The problem
DAO and Web3 finance teams often keep approval records, payment exports, and transaction receipts in separate files. Reviewing them manually can make missing receipts, duplicate references, amount mismatches, and unexplained transfers difficult to triage.

## What AEGIS does
AEGIS ProofFlow accepts customer-supplied, sanitized CSV/JSON exports and produces a deterministic reconciliation package:
- matched and exception records;
- JSON output for downstream review;
- a Markdown workpaper for finance/operations reviewers;
- a prioritized human-review queue;
- SHA-256 fingerprints for inputs and generated reports.

An optional, separately scoped EVM ERC-20 receipt check can compare a supplied claim with a transaction receipt and Transfer event. Dual-provider corroboration is available in the codebase, but provider independence and protocol finality are not guaranteed.

## First pilot scope
- One DAO or Web3 organization
- One reporting period
- One network: Arbitrum One
- Up to 100 authorization rows and 100 receipt rows
- Customer supplies sanitized exports
- Synthetic-data demonstration before any customer data
- Deliverables: JSON reconciliation, Markdown workpaper, exception queue, checksums

## What AEGIS is not
- Not an audit, assurance opinion, fraud verdict, or legal/accounting/tax advice
- Not a hosted SaaS or 24/7 monitoring service
- Not a wallet, custodian, signer, bridge, or transaction submitter
- Not proof that a governance authorization was legitimate
- Not a guarantee that every exception or loss will be detected

## Commercial process
1. Confirm workflow fit, reporting period, network, and data columns.
2. Demonstrate using synthetic records only.
3. Agree in writing on scope, acceptance criteria, fee, delivery window, data handling, retention, and USDC network.
4. Only after written agreement, accept the minimum sanitized data needed.
5. Run the supervised workflow and deliver the evidence package for human review.

No price, delivery SLA, or payment address is pre-approved in this brief. No customer, contract, or revenue is claimed until verified.

## Technical evidence
The current main branch includes Guardian health checks, OmniScan public opportunity discovery, ProofFlow reconciliation, an EVM receipt verifier, and dual-RPC corroboration logic. A Colab run on 2026-12-27 passed compilation and 47 unit tests on the then-current main revision. Subsequent candidate changes in PR #14 have not yet passed CI. The 358 opportunity leads from that run are unverified leads, not customers or revenue; the report reflects one execution rather than continuous monitoring.

## Links
- Repository: https://github.com/09193838754/ORION-AI
- Colab (main): https://colab.research.google.com/github/09193838754/ORION-AI/blob/main/notebooks/AEGIS_Guardian_Colab.ipynb
- Paid pilot scope: https://github.com/09193838754/ORION-AI/blob/main/docs/COMMERCIAL_PILOT.md
- Pilot FAQ: https://github.com/09193838754/ORION-AI/blob/main/docs/PILOT_FAQ.md
