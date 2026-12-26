# AEGIS HyperRoute Network Architecture

## Vision
HyperRoute is a non-custodial transaction-intelligence network: a policy and measurement layer that observes endpoint health, estimates execution cost, ranks viable paths, and can later coordinate user-approved submission through independent infrastructure providers.

## Network layers
1. **Telemetry layer** — probes chain ID, block height, latency, errors and fee estimates.
2. **Route registry** — describes endpoint role and capabilities. A read RPC and a submission-only Sequencer endpoint are not interchangeable.
3. **Decision layer** — filters wrong-chain and stale endpoints, then ranks by freshness and observed latency. It reports measurements, not guarantees.
4. **Execution adapters (future)** — provider-specific adapters for signed-transaction relay only after security review and explicit user approval.
5. **Receipt verifier (future)** — verifies transaction hash, receipt status, destination and confirmations independently.
6. **Settlement layer (future)** — charges a disclosed service fee only after verified successful fulfillment, with timeout and refund logic.

## Arbitrum One topology
- General RPC: https://arb1.arbitrum.io/rpc
- Direct Sequencer: https://arb1-sequencer.arbitrum.io/rpc
- The public RPC is a general-purpose endpoint. The direct Sequencer endpoint is submission-only and accepts `eth_sendRawTransaction` and `eth_sendRawTransactionConditional`. Do not probe it using read methods such as `eth_chainId`.
- Choosing a submission path affects how quickly a transaction reaches the Sequencer, not its ordering position. The chain's ordering policy governs ordering.

## Multi-provider resilience
The route registry is designed to accept multiple independently configured RPC providers. A provider is not trusted merely because it responds. Validate chain ID, freshness, latency distribution, rate limits, privacy policy, operational status and terms. Avoid sending the same signed transaction to multiple public endpoints unless nonce, privacy and duplicate-broadcast behavior are understood.

## AI policy
AI may summarize telemetry, detect anomalies, explain trade-offs and propose routes. Deterministic policy code must enforce chain allowlists, route capabilities, fee ceilings, user consent and kill switches. AI cannot approve or sign transactions.

## Revenue model (not enabled)
Possible model: disclosed routing/service fee per successfully delivered, user-authorized transaction, charged only after independent receipt verification. No revenue is earned merely by ranking a route. The MVP has no wallet, signer, broadcast, custody, escrow or fee collection.

## Reliability and safety
- Never claim a route guarantees inclusion, finality or a faster block.
- Distinguish RPC acknowledgement, Sequencer admission, soft confirmation and final settlement.
- Do not use a route whose chain ID or endpoint ownership cannot be verified.
- Enforce per-route timeouts, retry budgets and circuit breakers.
- Never automatically replace a transaction with different calldata, value, recipient or fee policy.
- Require explicit user approval before any future broadcast.
- Provide transaction status, failure explanation and refund path before charging.

## Current release boundary
The code in this branch is a planning/measurement MVP. Configured endpoints are not live-tested in this commit. No transaction is signed or sent and no fee is collected.
