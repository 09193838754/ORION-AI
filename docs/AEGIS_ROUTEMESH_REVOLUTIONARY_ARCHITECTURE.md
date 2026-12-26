# AEGIS RouteMesh — Network-on-Existing-Chains Architecture

## Executive idea

Do not launch a new L1/L2 chain and do not try to collect protocol gas fees. Build a non-custodial transaction service mesh on top of existing chains. AEGIS coordinates RPC providers, bundlers, paymasters, relayers and (later) independent solvers. It measures routes, selects an eligible provider, verifies outcomes, and charges a clearly disclosed AEGIS service fee.

The product is an overlay network / routing marketplace, not a new consensus network.

## The differentiator: measured routing + proof-of-service + fee settlement

Each participating infrastructure operator exposes a narrowly scoped adapter:
- RPC adapter: chain ID, head height, latency, error rate, fee quote and supported submission methods.
- Bundler adapter: ERC-4337 UserOperation support, simulation result, availability and quote.
- Paymaster adapter: supported tokens, sponsorship policy, limits, deposit/stake status and quoted cost.
- Relayer/solver adapter (later): supported intents, destination, fill quote, liquidity, completion evidence and refund policy.

AEGIS keeps a live capability map. It rejects wrong-chain, stale, unhealthy, unsupported or policy-violating providers. For each request it compares measured service quality and total disclosed cost. Provider selection is deterministic and explainable; no claim of guaranteed inclusion or finality.

## How a paid transaction works

### Track A — ordinary signed transaction (lowest-complexity first)
1. Wallet constructs and signs the transaction locally.
2. AEGIS receives only the already-signed transaction bytes and a user-approved quote; never a private key or seed phrase.
3. User pays the separately disclosed AEGIS service fee in advance, if the selected commercial policy requires prepayment.
4. A trusted on-chain verifier confirms exact chain, token, treasury, amount, job ID, expiry, successful receipt and confirmations.
5. AEGIS submits the signed bytes through the chosen provider only after explicit user approval.
6. AEGIS independently checks the transaction receipt and reconciles ambiguous submissions by transaction hash.
7. Refund is triggered under the published policy if AEGIS fails to provide the contracted service.

Important: the fee payment itself costs network gas. The user's transaction still pays its normal chain gas. A route can change the submission path, not the chain's ordering policy or guaranteed inclusion.

### Track B — gas abstraction with ERC-4337 (higher-value product)
1. A smart-account user creates and signs a UserOperation.
2. AEGIS compares compatible bundlers and paymasters.
3. A partner paymaster sponsors gas under its policy; it may accept ERC-20-based fee payment.
4. AEGIS charges a separately disclosed coordination/service fee through an audited payment flow.
5. The bundler submits the UserOperation; the EntryPoint/paymaster validation and post-operation accounting run on-chain.
6. AEGIS verifies UserOperation/transaction outcome before recording service completion.

This is the stronger user experience: customers may pay in a supported token instead of holding the chain's native gas token. However, sponsorship requires a funded paymaster deposit/stake, provider agreements, abuse controls and audited contracts. It is not a zero-capital feature unless a partner funds sponsorship.

### Track C — cross-chain intents (later)
1. User signs an intent specifying source asset, destination chain/asset, minimum output, expiry and refund conditions.
2. Multiple independent solvers submit competing quotes.
3. User chooses/authorizes a quote.
4. Solver fills the destination leg using its own liquidity.
5. Settlement verifies fulfillment and releases escrow/payment according to the integrated protocol.
6. AEGIS earns a disclosed coordination fee only under the settlement contract and agreed terms.

Do not build a new bridge or custody customer assets in the MVP. Integrate an established settlement protocol only after security and legal review.

## Revenue model

AEGIS revenue must be distinct from native network gas:
- A fixed, disclosed routing/service fee per successfully fulfilled job; or
- a disclosed percentage with a cap and minimum; or
- B2B monthly/API pricing for measured routing and monitoring.

For the first customer, sell a limited integration-readiness / route-health pilot. Do not market live transaction execution until the executor, payment verifier, persistent idempotency, refund flow and monitoring are production-ready.

## Initial deployment plan

### Stage 0 — no-capital proof
- Arbitrum One only.
- Read-only probes against authorized public/provider RPC endpoints.
- Collect latency, p50/p95, head lag, errors, gas estimate and provider cost.
- Produce signed/timestamped route-health evidence.
- No transaction submission, no customer funds, no paid SLA.

### Stage 1 — partner-backed paid routing
- Integrate one established RPC provider and one ERC-4337 bundler/paymaster partner.
- Use partner infrastructure and partner-funded gas sponsorship; AEGIS does not operate a node or stake funds.
- Add a trusted payment verifier, unique job IDs, replay protection, persistent database and refund mechanism.
- Execute only explicitly approved UserOperations.
- Security review and testnet validation before any mainnet value.

### Stage 2 — multi-chain mesh
- Add chain adapters only after independent tests and partner availability.
- Candidate networks are chosen by real customer demand, not by a claim of universal coverage.
- Add provider competition, route reputation, per-chain fee policies and failover.

### Stage 3 — intent solver marketplace
- Integrate established cross-chain settlement; do not invent bridge security.
- Allow vetted solvers to compete on price, fill time and reliability.
- Settle from verified fulfillment evidence.

## Critical safeguards

- Never request or store seed phrases/private keys.
- Never submit a transaction without explicit user authorization.
- Never treat an RPC acceptance response as proof of inclusion; independently verify the receipt.
- Do not retry an ambiguous transaction blindly; reconcile by hash.
- Enforce one payment hash per job and one job per payment, persistent idempotency, expiry and replay protection.
- Separate network gas, paymaster sponsorship cost, provider cost and AEGIS service fee.
- Do not promise faster ordering, block inclusion, finality, uptime or profit.
- No production fee collection before treasury ownership, verifier, refund path, security review and terms are complete.

## Why this can be differentiated

The innovation is not another RPC proxy. It is a provider-neutral, evidence-driven coordination layer that:
1. scores real route quality over time rather than trusting static provider claims;
2. combines RPC, bundler and paymaster capability into one route decision;
3. makes cost and failure/refund terms explicit before authorization;
4. records verifiable service outcomes for fee settlement;
5. later opens route selection and intent fulfillment to competing operators.

## Current status

This document is an architecture proposal, not a deployed network. Existing HyperRoute code is an early read-only Arbitrum prototype plus policy modules. It does not yet collect money or execute customer transactions.
