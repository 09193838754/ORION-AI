# Safe Evidence Report – Pilot ($750)

## What this pilot delivers

A read-only evidence report for one Safe on Arbitrum One.

- Review up to 50 recent executed Safe transactions.
- Match the transaction evidence against a payment/grant CSV supplied by the client.
- For each reviewed item, record the execution date, transaction hash, Arbiscan link, recipient and amount when the source exposes them.
- Classify each item as **MATCHED**, **UNMATCHED**, or **UNKNOWN**. A match means the supplied record is consistent with the on-chain fields reviewed; it is not an audit opinion or proof of the real-world purpose of a payment.
- Deliver a concise management summary and an evidence/limitations section.

**Pilot price:** $750, payable in USDC under a separately agreed scope and payment arrangement. No payment has been received and no customer engagement is implied by this page.

## What this service does not require

- No private keys, seed phrases, wallet connection, signatures or custody.
- No transaction submission or control of the Safe.
- No guarantee that every payment can be identified or matched.
- No financial, legal or smart-contract audit opinion.

## Public demonstration source

**Demonstration Safe:** Arbitrum Foundation Safe  
`0x140e4D8d4229D5437EfD6FC1BEeB86Cb2bCF9D98`

- [Open Safe dashboard](https://app.safe.global/home?safe=arb1:0x140e4D8d4229D5437EfD6FC1BEeB86Cb2bCF9D98)
- [Open address on Arbiscan](https://arbiscan.io/address/0x140e4D8d4229D5437EfD6FC1BEeB86Cb2bCF9D98)
- [Safe Transaction Service – Arbitrum API documentation](https://docs.safe.global/core-api/transaction-service-reference/arbitrum)
- [Safe Transaction Service – latest 20 transactions API endpoint](https://api.safe.global/tx-service/arb1/api/v2/safes/0x140e4D8d4229D5437EfD6FC1BEeB86Cb2bCF9D98/all-transactions/?limit=20)

The public governance discussion contains an Arbitrum Foundation representative's confirmation that this multisig is under Foundation control: [Arbitrum governance discussion](https://arbitrum.proposals.app/02c66036-b19e-40c1-8879-bed0d492db1e).

### Demonstration report status

**Not yet populated with extracted transaction rows.** The API endpoint and public explorer are linked as primary verification sources, but the latest 20 records have not yet been successfully retrieved and independently checked in this workspace. Therefore this page is an offer and report specification, **not a completed transaction report**. No dates, amounts, recipients or transaction hashes are fabricated.

When the public data is retrieved, the sample table will use this format:

| Date (UTC) | Transaction hash / Arbiscan | Amount | Recipient | Evidence status |
|---|---|---|---|---|
| To be populated from API | To be populated from API | If available | If available | Pending verification |

**Sample limitation statement:**  
“This sample only shows transactions recorded as executed for the public Safe and links each record to its on-chain transaction evidence. It has not been reconciled against any grant or payment ledger. The paid pilot adds comparison against the client's supplied payment records and explicitly identifies MATCHED, UNMATCHED and UNKNOWN items.”

## Short outreach message (draft only – not sent)

Hi, I build evidence reports for Safe treasuries on Arbitrum.  
I match recent transactions with your payment records and deliver a clear report with tx hashes.  
The first pilot is $750 (USDC).  
Would you like to see a sample?

## Delivery assumptions

- One Safe on Arbitrum One.
- Up to 50 recent executed transactions.
- Client supplies the payment/grant CSV and explains its columns.
- Delivery target: within five business days after scope, source data and payment are agreed.
- Any inaccessible, ambiguous or unsupported records are marked UNKNOWN rather than guessed.

## Important limitations

This is an evidence-organization and reconciliation service, not an independent financial audit, legal opinion, proof of grant eligibility, or guarantee that funds were used for a stated purpose. Token amounts and USD equivalents are reported only when their source and conversion basis are explicit. The client should verify all conclusions before relying on them for governance, accounting or compliance decisions.
