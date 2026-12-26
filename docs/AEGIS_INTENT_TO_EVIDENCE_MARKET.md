# AEGIS Intent-to-Evidence Market (IEM)

## The product idea

Instead of trying to become another RPC endpoint or launching a new blockchain, AEGIS becomes a neutral coordination layer where infrastructure providers compete to fulfil a customer's transaction intent.

A customer describes the job (network, required capability, fee ceiling, latency ceiling, reliability floor, privacy floor). RPC, Bundler, Paymaster, and later Relayer/Solver providers submit bounded offers. AEGIS rejects offers that fail the customer's constraints, ranks the remaining offers using a transparent score, and records why a provider was selected.

The differentiator is **Intent-to-Evidence**: a route recommendation is tied to a measurement/quote reference and explicit policy decision, not an unexplained AI guess. Over time, opt-in and privacy-safe outcome data can help compare providers by real observed performance.

## Why this could be commercially useful

- Providers compete for each eligible job rather than AEGIS owning expensive infrastructure.
- Wallets and dApps can set their own maximum fee, latency, reliability, and privacy requirements.
- AEGIS can monetize B2B API access, provider lead/fulfilment fees, or enterprise analytics after legal and operational review.
- The initial product can be sold as a route-selection and evidence pilot without handling customer assets.
- The same intent schema can later support ERC-4337 Bundlers/Paymasters and cross-chain solvers through separate adapters.

## Implemented prototype

The hyperroute/intent_market.py module implements:
- a customer routing intent with explicit constraints;
- provider offers with capabilities, fee, estimated network cost, p95 latency, reliability, privacy, expiry, and evidence reference;
- deterministic rejection reasons and ranking;
- a reviewable decision record.

Run the unit tests:

    python -m unittest tests.test_intent_market

## Example integration contract

1. Customer creates a unique intent ID and states constraints.
2. Providers return offers referencing measurement evidence and expiry.
3. AEGIS validates and ranks offers; no eligible offer means no route is selected.
4. Customer reviews the winning offer and explicitly authorizes any later action.
5. A separately audited adapter executes only after independent payment/authorization checks.
6. Outcome evidence is checked independently; disputes/refunds follow published terms.

## Critical trust boundary

The prototype does not verify provider signatures, provider identity, evidence authenticity, escrow, payment, transaction inclusion, or refunds. evidence_ref is only a reference string. Before production, add authenticated provider identities, signed quotes with nonce and expiry, replay protection, persistent job/payment state, independent chain receipt verification, dispute/refund logic, security review, and customer consent.

Never let a provider self-certify its own success. Never accept a client-supplied "paid" boolean as payment proof. Never take private keys or seed phrases. Never claim that a better RPC score guarantees transaction inclusion or finality.

## Commercial wedge

Start with an integration-readiness pilot for one Arbitrum wallet/dApp: measure its current providers, run the intent engine over approved alternatives, and deliver an evidence-backed route policy. The first paid offer is analytics/integration work, not a promise of live transaction acceleration.

## Roadmap

- Phase 1: read-only audit + intent-market decision engine.
- Phase 2: authenticated provider quote adapters and signed offer verification.
- Phase 3: customer opt-in API and independent outcome attestation.
- Phase 4: audited ERC-4337 Bundler/Paymaster integrations.
- Phase 5: cross-chain solver offers using established settlement protocols, never a home-built bridge or custody layer.
