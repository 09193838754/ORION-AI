# AEGIS ProofFlow — Synthetic Reconciliation Workpaper Sample v1

> **IMPORTANT: Entirely synthetic demonstration data.** Every identifier, address, amount, transaction hash, date and record below is fabricated for illustration. These are not real transactions, not a real customer case and not chain-verified evidence.

**Generated:** 2027-01-01  
**Network:** Example EVM network (fictional)  
**Program:** Demo Community Grants  
**Period:** 2026-10-01 through 2026-10-31  
**Records:** 4  
**Verification level:** SYNTHETIC_DEMO_ONLY — no RPC or explorer queries performed

## 1. Executive summary

This example demonstrates how ProofFlow separates apparent matches from incomplete or absent evidence. It does not estimate financial loss, infer fraud, establish recipient identity or make an audit conclusion.

| Record | Expected amount | Synthetic evidence | Result |
|---|---:|---|---|
| DEMO-AUTH-001 | 1,000 DEMO | One fabricated receipt with matching amount and reference | MATCHED_CANDIDATE |
| DEMO-AUTH-002 | 750 DEMO | Fabricated receipt for 500 DEMO | PARTIAL |
| DEMO-AUTH-003 | 300 DEMO | No receipt supplied in the demo input | UNKNOWN |
| DEMO-AUTH-004 | 200 DEMO | Two fabricated receipts point to the same source record | DUPLICATE_CANDIDATE |

**Important:** MATCHED_CANDIDATE is a field-alignment result only. It is not proof that a payment was authorized, received by the intended beneficiary, or correctly valued.

## 2. Synthetic reconciliation register

| Source record ID | Expected | Candidate receipt | Observed | Status | Reviewer note |
|---|---:|---|---:|---|---|
| DEMO-AUTH-001 | 1,000 DEMO | DEMO-TX-0001 | 1,000 DEMO | MATCHED_CANDIDATE | Amount/reference align in synthetic fixture |
| DEMO-AUTH-002 | 750 DEMO | DEMO-TX-0002 | 500 DEMO | PARTIAL | 250 DEMO difference; investigate split/short payment |
| DEMO-AUTH-003 | 300 DEMO | None | Unknown | UNKNOWN | Receipt evidence absent from supplied fixture |
| DEMO-AUTH-004 | 200 DEMO | DEMO-TX-0004A and DEMO-TX-0004B | 200 DEMO each | DUPLICATE_CANDIDATE | Two candidate receipts; do not sum or infer duplicate payment without review |

## 3. Exception register

| Exception ID | Record | Type | Reason | Required human action |
|---|---|---|---|---|
| DEMO-EX-01 | DEMO-AUTH-002 | PARTIAL | Observed fixture amount below expected amount | Check payment schedule, fees, split payments and source records |
| DEMO-EX-02 | DEMO-AUTH-003 | INSUFFICIENT_EVIDENCE | No receipt included in input | Request evidence or retain as unknown |
| DEMO-EX-03 | DEMO-AUTH-004 | DUPLICATE_CANDIDATE | Multiple candidate receipts for one authorization | Verify transaction uniqueness and program rules |

## 4. Minimum production evidence fields

A real engagement should capture, where available:
- source authorization/payout record ID and source document reference;
- chain identifier and contract/program identifier;
- transaction hash, block number, event/log index and timestamp;
- token contract, token decimals, raw amount and normalized amount;
- matching rule/version and match rationale;
- source URL/provider, retrieval timestamp and independent verification result;
- valuation source/timestamp/method if USD valuation is requested;
- reviewer disposition and immutable output manifest.

Missing fields must remain explicitly unknown; they must not be silently inferred.

## 5. Production verification gates

Before this format is used for a customer:
1. Independently query a trusted RPC and/or explorer for chain identity, transaction inclusion, block and event fields.
2. Confirm token contract and decimals; do not rely only on token symbols.
3. Reconcile raw integer amounts before formatting.
4. Document source provenance, timestamp and valuation methodology.
5. Re-run deterministic checks and generate a SHA-256 manifest for the final export.
6. Have a human reviewer approve exceptions and final interpretations.

## 6. Limitations

This synthetic example is not evidence of product accuracy on live customer data. It does not prove completeness of blockchain indexing, authorization, beneficial ownership, sanctions status, absence of fraud, financial-statement accuracy, revenue, profit or recoverable assets. No customer data or real wallet identifiers are included.
