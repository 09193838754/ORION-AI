# AEGIS Public Grant Disbursement Review — Uniswap UAC Season 3
**Report date:** 2026-12-31  
**Evidence cutoff:** Public sources retrieved on 2026-12-31; primary governance report is dated 2025-04-16 and its accounting snapshot is stated as 2025-04-14.  
**Status:** Preliminary public-record review. Not an audit, investigation, assurance opinion, or allegation of misconduct.

## 1. Executive summary

This sample tests whether AEGIS can turn public DAO governance and treasury disclosures into a useful, cautious grant-disbursement evidence report.

The strongest finding is not that a payment was improper. It is that the public record contains multiple layers of evidence—governance authorization, multisig custody, program-level accounting, reported disbursement, and deliverable references—that must be joined carefully. A public report can make these relationships easier to review while clearly identifying gaps.

The Uniswap Accountability Committee (UAC) Season 3 report describes its responsibility for custody and disbursement of DAO-approved funds, program accounting, and reconciliation across multisig wallets. It reports 28,459,760 UNI sent from the Timelock between September 2024 and April 2025, including 550,823 UNI allocated to DAO-led programs and sent to the UAC Primary Wallet; 10 of 12 onchain votes executed in that period directed capital to the UAC. These are figures reported by the UAC, not independently recomputed in this sample.  
Source: https://gov.uniswap.org/t/uniswap-accountability-committee-uac-season-3-report/25467

## 2. Scope and method

**Scope:** Publicly described UAC Season 3 program movements and disbursement examples in the April 16, 2025 governance report.

**Sources used:**
- UAC Season 3 report: https://gov.uniswap.org/t/uniswap-accountability-committee-uac-season-3-report/25467
- UAC Charter (August 2025): https://gov.uniswap.org/t/uniswap-accountability-committee-charter/25807
- Uniswap Foundation grants FAQ: https://www.uniswapfoundation.org/faqs

**Method:** Extract the stated governance/program purpose, reported amount, stated payment/disbursement status, deliverable or condition reference, and what remains independently verifiable. No wallet signature, private information, or customer data was used.

**Important boundary:** This is a review of published statements and linked public references. This sample did not independently fetch and decode every transaction receipt, reconcile all token transfers, inspect multisig signatures, or authenticate offchain invoices and deliverables. Therefore it does not label any case “fully verified onchain.”

## 3. Evidence register

| Case | Publicly reported facts | Evidence status | What is not established by this sample |
|---|---|---|---|
| Forse grant | UAC says Forse was tasked with retrospective analysis of incentive campaigns on Base, Arbitrum, Blast, and Scroll; final deliverable/dashboard is linked; $60,000 was paid in March 2025. | **Reported in primary governance report**; deliverable link referenced. | Exact transaction hash, token/fiat rail, recipient address, exact executed amount, invoice, and independent content/quality assessment of deliverable. |
| Tally grant | UAC reports a $500,000 program over eight equal disbursements; two payments of $62,500 had been made; payments were tied to quarterly plans and prior-quarter progress/upkeep. | **Reported in primary governance report**. | Exact transaction hashes, recipient wallet, payment asset/rail, and independent verification of each quarterly acceptance record. |
| Oku integrations | UAC reports Oku was paid $105,000 twice during Season 3 for Gnosis and Celo integrations. | **Reported in primary governance report**. | Exact transaction hashes, asset/recipient, detailed acceptance evidence for each integration. |
| Sonic incentives | UAC reports only 40% of the capital was disbursed after the Sonic strategy changed; UAC says it spent $100,000 of its $250,000 allocation and retained a surplus. | **Reported in primary governance report**. | Transaction-level mapping of all incentive recipients and independent recomputation of the remaining balance. |
| X Layer / Oku condition | UAC reports $105,000 in UNI was sent to the UAC from the proposal, conditional on $1M POL liquidity; X Layer later backed out; Oku was not paid; the $105,000 remained in the Primary UAC Wallet as surplus. | **Reported in primary governance report**. | Independent onchain proof of the inflow and current balance; exact proposal execution and transaction identifiers were not checked here. |

## 4. Preliminary classifications

These classifications describe the **public evidence available in the cited report**, not the integrity of any recipient or organization.

- **Forse — Public narrative and deliverable reference present; transaction-level corroboration incomplete.** The report states the $60,000 payment and links the final deliverable/dashboard. A transaction receipt and independently reviewable acceptance evidence are not established in this sample.
- **Tally — Program schedule and two reported instalments present; transaction-level corroboration incomplete.** The report provides a total program budget and two equal payments but this sample does not link each payment to an onchain receipt.
- **Oku — Aggregate payment statement present; transaction-level corroboration incomplete.** The report states two $105,000 payments, but no transaction-by-transaction mapping was conducted.
- **Sonic — Partial-disbursement explanation present; reconciliation requires underlying transfer rows.** The report says $100,000 spent from a $250,000 allocation and describes the remaining surplus. This sample has not independently reconciled the wallet flows.
- **X Layer — Conditional allocation and non-payment explanation present; transaction-level corroboration incomplete.** The report says funds remained with UAC and Oku was not paid after the condition failed. The public narrative is not itself proof of the current balance.

**No case is classified as misconduct, fraud, theft, or confirmed irregularity.** Missing transaction-level evidence in this limited review means “not independently corroborated here,” not “the transaction did not occur.”

## 5. Risk and evidence-gap register

| Gap | Why it matters | Next evidence needed |
|---|---|---|
| Governance proposal → Timelock execution | A proposal or vote alone does not prove execution. | Exact proposal ID, execution transaction hash, decoded calldata, and successful receipt. |
| Timelock → UAC multisig | Treasury outflow must be distinguished from subsequent custody and payment. | ERC-20 transfer logs, recipient address, token contract, block/time, and receipt status. |
| UAC multisig → recipient | Program-level totals can hide multiple payments and returns. | Safe transaction records, executed transaction hashes, token transfers, and recipient mapping. |
| Payment → deliverable/acceptance | A transfer does not prove milestone completion or work quality. | Public deliverable, dated acceptance/receipt record, KPI or milestone sign-off. |
| Balance / surplus / deficit | Dollar values can move with UNI price and accounting assumptions. | Reconcile token units separately from USD valuation and disclose valuation timestamp/price source. |
| Confidentiality | Some grants and partner terms may legitimately be private. | Report only what is public or authorized; classify non-public evidence as unavailable, not adverse. |

## 6. What this sample says about product-market fit

**Evidence of a real workflow:** The UAC Charter describes custody, disbursement after authorization, receipts for completed work/KPI fulfilment, program accounts, and periodic reporting. The Season 3 report documents examples and explicitly explains the use of an intermediary escrow group and SafeNotes.

**Commercial hypothesis:** Other DAOs, grant administrators, delegates, and treasury working groups may value an independent, reproducible public-record review that connects governance decisions, program accounting, transaction evidence, and deliverable references.

**Not proven:** This does not prove Uniswap wants to buy the service, that its existing controls are insufficient, or that a third-party review is welcome. UAC already describes its own accounting and transparency processes and has SafeNotes. AEGIS must demonstrate incremental value rather than imply that no controls exist.

## 7. Recommended paid pilot (proposal only)

- One DAO/grant program and one reporting period.
- Up to 20 publicly documented disbursement cases, only where source records are available.
- Evidence map for each case: proposal/authorization → execution → custody/transfer → recipient → deliverable/acceptance reference.
- Three public-evidence classifications: **documented across available sources**, **partially documented**, **not independently corroborated from public sources**.
- A source register, reproducible methodology, exception log, and concise executive summary.
- No allegations, identity attribution beyond published records, private data collection, smart-contract audit, or legal assurance.
- Price and timing remain **to be quoted after discovery**; no validated market price is claimed.

## 8. Go / no-go test

1. Ask 10 relevant organizations or independent delegates whether they need an independent public-evidence review.
2. Count only real conversations and explicit requests for a sample or proposal.
3. Seek one paid pilot only after the buyer confirms scope, procurement, security, jurisdiction, and lawful payment route.
4. If there are no serious discovery conversations or pilot requests after 30 days, revise the buyer/problem hypothesis before building more software.

## 9. Sources

1. UAC Season 3 Report (April 16, 2025): https://gov.uniswap.org/t/uniswap-accountability-committee-uac-season-3-report/25467
2. UAC Charter (August 2025): https://gov.uniswap.org/t/uniswap-accountability-committee-charter/25807
3. Uniswap Foundation grants FAQ: https://www.uniswapfoundation.org/faqs

---
**Prepared by:** AEGIS — Public Grant Disbursement Review (prototype methodology)  
**Limitations:** Desk-based public-source review only. No independent transaction-level reconciliation has yet been completed for the cases above.
