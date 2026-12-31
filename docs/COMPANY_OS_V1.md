# AEGIS Company OS v1 — controlled commercial operations

**Status:** feature-branch implementation, not merged, deployed, or connected to external services.

## Purpose
Add a deterministic policy core for the commercial workflow around AEGIS ProofFlow:
lead qualification, pipeline state transitions, crypto-only pilot policy, compliance holds, revenue recognition, and approval gates for sensitive actions.

## Initial pilot boundary
- Product: AEGIS ProofFlow, supervised evidence-reconciliation workpaper.
- Network: Arbitrum One (chain ID 42161).
- Payment asset: USDC only for the initial pilot policy.
- Payment method: crypto only; bank/fiat payment proposals are blocked by product policy.
- No custody, private keys, signing, transaction submission, trading, or asset movement.
- No client data is accepted until written scope, consent, data handling, retention, and applicable compliance checks are complete.

## Workflow
1. DISCOVERED → QUALIFIED → DRAFT_READY.
2. A human approves the exact outreach content and recipient.
3. CONTACTED → REPLIED → PILOT_SCOPED.
4. Draft contract records scope, acceptance criteria, price, USDC network, delivery, data handling, retention, jurisdiction, and dispute terms.
5. Human legal/compliance review must be complete before the proposal can reach human contract review.
6. Contract signature and external communications remain human actions.
7. Revenue is recorded only after a signed contract and user-confirmed receipt of payment.

## Decision meanings
- BLOCK: policy conflict or failed review; do not proceed.
- HOLD: required evidence or review is missing/incomplete.
- READY_FOR_HUMAN_REVIEW: supplied checks passed; not an acceptance, legal opinion, signature, or payment instruction.

## Automation boundary
The module validates state transitions and policy inputs only. It does not send email, create a binding offer, sign, invoice, connect a wallet, or move funds. Sensitive actions require an approval record bound to the exact action, recipient, and SHA-256 content fingerprint; even a passing gate only prepares the action for a human operator.

## Compliance
Crypto-only is a commercial preference, not a way around sanctions, KYC, tax, AML, consumer, or contract requirements. A qualified reviewer must assess the counterparty and the jurisdictions involved. A failed sanctions or legal review blocks the deal; missing evidence places it on hold.

## Verification status
Unit tests are added in `tests/test_company_os.py`. They have **not yet been executed** because the repository's GitHub Actions has no recorded workflow runs and account-level Actions availability has previously been disabled. Do not describe this feature as tested or production-ready until tests execute successfully.
