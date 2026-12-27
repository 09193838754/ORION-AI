# AEGIS Settlement Truth Layer (STL) — Product & Engineering RFC v1

**Status:** Phase A implementation in progress on a review branch — not deployed, not an audit, and not a claim of production readiness.  
**Product thesis:** Make a payment's full evidence chain portable and independently reviewable across EVM networks, rather than building another bridge, token, or generic dashboard.

## 1. The costly problem to solve

DAO treasuries, grant operators, Web3 accountants, and protocol finance teams often need to answer:

> Was this specific obligation authorized, paid to the intended beneficiary, on the intended network and asset, for the correct amount, and sufficiently final that the evidence can be relied upon?

A CSV match is not on-chain proof. A successful transaction receipt is not proof of authorization. A transfer event seen from one RPC endpoint is not, by itself, proof of canonical finality. Cross-chain workflows add correlation, asynchronous settlement, token identity, and partial-fill ambiguity.

AEGIS already has deterministic authorization/receipt reconciliation and a read-only EVM receipt verifier, but they currently stop short of a complete evidence lifecycle. This is the gap to own.

## 2. Product: Settlement Truth Layer

A read-only evidence layer that converts a payment claim into a versioned, reproducible **Settlement Evidence Package**. It does not custody funds, bridge assets, execute payments, or replace a chain's consensus/finality rules.

### Evidence states (never collapse these into a single green check)

- INPUT_MATCHED: supplied authorization and supplied receipt fields match.
- INCLUDED_UNCONFIRMED: an RPC receipt exists and contains the exact requested event, but configured confirmation/finality policy is not met.
- CANONICALITY_CHECKED: the receipt's block hash matches the block currently returned at that height by the same RPC endpoint. This is a consistency check, not independent consensus proof.
- FINALITY_POLICY_MET: a network-specific, explicitly configured confirmation policy is met. This is an operational threshold, not a universal proof of finality.
- INDEPENDENT_RPC_AGREEMENT: a second independently operated RPC provider returns matching chain, receipt, block hash, and event evidence.
- AUTHORIZATION_MATCHED: the event matches a supplied authorization under explicit fields.
- PARTIAL, MISMATCH, FAILED, UNKNOWN, RPC_ERROR, NOT_EVALUABLE: exception states.

A package may carry several evidence flags simultaneously. Never label a transfer simply VERIFIED when only one layer was checked.

## 3. Evidence pipeline

1. **Obligation intake:** accept sanitized CSV/JSON authorization data. Preserve source filename, row number, import time, and SHA-256 digest.
2. **Claim normalization:** normalize chain ID, token contract, recipient, optional sender, amount in raw units, tx hash, and optional cross-chain correlation ID. Never infer token decimals or symbol from user input alone.
3. **Receipt retrieval:** query a configured RPC endpoint; validate eth_chainId, transaction hash, successful receipt status, block number/hash, and exact ERC-20 Transfer log.
4. **Canonicality and maturity:** fetch the block at the receipt height and compare its hash; read latest height and calculate confirmations using an explicit per-chain policy. Mark pending if policy is not met. Recheck on later runs to detect a changed/missing receipt.
5. **Independent corroboration:** where a second provider is configured, compare chain ID, receipt status, block hash, transaction hash, and matched log fields. Provider independence must be declared; two URLs backed by the same vendor do not count as independent.
6. **Authorization reconciliation:** compare the event to the authorized sender (when specified), recipient, token, amount, chain, and payment reference. A successful transfer alone does not establish governance legitimacy.
7. **Evidence package:** emit machine-readable JSON, human-readable exception workpaper, SHA-256 manifest, source/provider metadata, policy version, timestamps, and explicit limitations.
8. **Review queue:** route conflicting, partial, stale, pending-finality, or unsupported transfer types to a human. Never auto-resolve ambiguity.

## 4. Critical defects / limitations to close in the current MVP

- Current rpc_verifier.py uses one RPC endpoint and checks only receipt status plus token/recipient/amount event fields.
- It does not check the receipt block hash against the canonical block at that height.
- It does not enforce a confirmation/finality policy.
- It does not compare the optional from address in the ERC-20 event against an authorized sender.
- It does not provide a second-provider comparison.
- It does not support native transfers, internal calls, non-EVM chains, or bridge-specific settlement correlation.
- Its VERIFIED_ONCHAIN label can be read too broadly; it must be renamed or surrounded by explicit evidence flags before commercial use.

These are product correctness gaps, not cosmetic bugs. Until closed, market the verifier only as a narrow ERC-20 receipt-event matcher.

## 5. Initial market wedge and paid pilot

**Buyer:** DAO treasury operators, grant program administrators, Web3 accounting firms, and protocol finance teams that already export payment authorizations and transaction records.

**First paid job:** reconcile one reporting period of outgoing stablecoin grants/payments on one EVM network, identify exceptions, and produce an evidence package that another finance operator can reproduce.

**Pilot scope:** one network; one period; up to 100 authorizations and 100 receipts; sanitized exports; no private keys; no wallet connection; no transaction signing. Add RPC checks only after the network, token contract, provider policy, and data handling are agreed.

**Value hypothesis to test with buyers:** reduce manual evidence collection and exception investigation time, while making the limits of each claim explicit. Do not claim savings or accuracy until measured on customer-approved sample data.

**Commercial model to test:** fixed-fee paid evidence pilot, then recurring reporting or API access only if customers demonstrate repeat usage. No public price is approved in this RFC. Agree scope, fee, data retention, delivery, and USDC network in writing before processing customer data.

## 6. Differentiation

- Evidence states are layered: input agreement, event inclusion, canonicality consistency, maturity policy, provider corroboration, and authorization are distinct.
- Every conclusion is reproducible from a versioned policy and hashed input/output package.
- Exceptions are first-class outputs, not hidden behind a green dashboard.
- Read-only by design; no bridge, custody, signing, or autonomous fund movement.
- Start with one high-value workflow and expand only after tests and buyer validation.

This is not a new blockchain consensus protocol and should not be marketed as one. The innovation is a trustworthy settlement-evidence layer that sits across existing chains without pretending to control them.

## 7. Build sequence and release gates

### Phase A — correctness (first implementation committed to review branch)
- Implemented receipt block-hash consistency check against the same RPC provider.
- Implemented configurable confirmation threshold (default 12) with PENDING_CONFIRMATIONS and CONFIRMATION_THRESHOLD_MET states. This is explicitly not protocol finality.
- Implemented optional expected sender matching against the ERC-20 Transfer event sender topic.
- Added tests for changed block hash, pending/mature thresholds, sender mismatch/match, failed/missing receipts, malformed block hash, wrong network, and invalid policy.
- Replaced the broad VERIFIED_ONCHAIN success label with the narrower CONFIRMATION_THRESHOLD_MET label.
- Added policy version, provider count, and explicit limitations to the report.
- Still outstanding: independent second-provider corroboration and cross-chain settlement adapters.

### Phase B — independent corroboration
- Support a second read-only RPC endpoint.
- Compare exact normalized evidence; return RPC_DISAGREEMENT instead of selecting a winner.
- Add endpoint health and rate-limit handling; never silently downgrade to one provider.

### Phase C — cross-chain correlation
- Add adapter interfaces for intent/bridge correlation IDs and source/destination legs.
- Start with documented public event formats and explicit protocol allowlists.
- Never assume that two matching token transfers constitute a successful bridge settlement.
- Require both legs and protocol-specific settlement evidence before declaring a cross-chain intent complete.

### Phase D — customer validation
- Run a synthetic demo and a customer-provided sanitized sample.
- Measure analyst time, exception precision, false-positive/false-negative cases, and reproducibility.
- Only publish claims supported by measured results and customer permission.

**Release gates:** unit tests must pass in the target runtime; synthetic adversarial fixtures must pass; no private keys or transaction methods; evidence package reproducible; docs accurately describe unsupported cases; human review required for ambiguity. The review-branch changes have not yet been executed in the user's Colab runtime. No mainnet contract deployment is part of this plan.

## 8. Threat model and non-goals

Threats include RPC omission/lying, stale indexers, chain reorgs, token impersonation, malicious or malformed CSVs, duplicate payments, partial payments, incorrect decimals, bridge message spoofing, and provider concentration. Mitigations include strict input validation, explicit provider provenance, block-hash rechecks, confirmation policies, independent corroboration, hashes, exception states, and human review.

Non-goals for v1: issuing a token, creating a new L1/L2, operating a bridge, holding customer funds, guaranteeing finality across all chains, giving audit/legal/tax opinions, or claiming coverage of every blockchain.

## 9. Success metrics

- Percentage of sampled payment claims with reproducible evidence packages.
- False FINALITY_POLICY_MET rate in adversarial/reorg fixtures (target: zero in test suite).
- RPC disagreement and unknown rates, reported rather than hidden.
- Median analyst minutes per 100 payment rows versus the buyer's baseline.
- Paid pilots completed, repeat usage, and actual collected fees. Leads, emails, test runs, and bounty listings are not revenue.

## 10. Decision

Build the Settlement Truth Layer as the next AEGIS product direction. Do not launch a new chain or deploy a token to solve a problem that can be solved more safely as a cross-chain evidence protocol. First make the current verifier honest about canonicality and finality, then validate the workflow with one paying treasury/accounting buyer.
