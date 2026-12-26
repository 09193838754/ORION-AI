# HyperRoute Adaptive Intelligence & Revenue Policy (MVP)

## Goal
Increase the share of transactions routed through AEGIS by offering wallets, dApps,
and transaction relayers a low-friction routing API. The product competes on
measured reliability, freshness, latency, cost transparency, and verifiable outcomes.

## Decision loop
1. Observe only endpoints explicitly configured by an operator.
2. Collect per-endpoint latency, p95 latency, head lag, success/error rate,
   estimated service cost, and privacy classification.
3. Reject disabled, wrong-chain, stale, slow, or unreliable routes.
4. Rank eligible routes using a deterministic weighted score.
5. Apply circuit breakers and retry budgets in the future execution service.
6. Verify the transaction receipt independently before recording a completed job.

The current implementation is decision logic only. It does not probe live RPCs,
sign or broadcast transactions, custody assets, or collect fees.

## Distribution strategy
- Publish a simple integration API/SDK for wallets and dApps.
- Offer a free, rate-limited routing tier to reduce adoption friction.
- Offer paid outcome-based routing with a disclosed quote before submission.
- Integrate with independent relayers and wallet providers; do not claim a large
  market share until actual partner traffic is measured.
- Track routed volume, successful receipts, p50/p95 latency, error rate,
  cost per successful transaction, opt-in rate, and net revenue.

## Fee model
The reference quote is 5 basis points (0.05%) with a $0.01 minimum and $2 cap.
This is a configurable example, not a deployed tariff. A fee must be disclosed
and accepted before submission, and may become eligible only after a successful
receipt and verified destination. Actual collection requires a separately reviewed
payment adapter or audited contract; this repository does not collect funds.

## Safety and chain-specific limits
- Arbitrum One is the only MVP chain.
- Direct Sequencer endpoint is submission-only; never use it for read probes.
- A route can affect arrival path, not transaction ordering or guaranteed inclusion.
- No seed phrases/private keys; no signing or broadcasting in this MVP.
- No automatic charge without explicit opt-in, verified destination, and a separate
  approved payment mechanism.
- Do not retry blindly after an ambiguous submission; reconcile by transaction hash.

## Go-to-market acceptance criteria
Before production: live read-only provider measurements, load tests, independent
receipt verification, idempotency, timeout/reconciliation, security review,
privacy/terms review, provider redundancy, and an opt-in pilot with a wallet/dApp.
