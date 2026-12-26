# AEGIS HyperRoute — MVP specification

## Product promise
A non-custodial transaction-path intelligence layer. It measures available RPC submission paths, estimates fees and latency, explains trade-offs, and later may route a user-approved, already-signed transaction through a vetted relay. It must never claim it can override a chain's consensus, sequencer ordering policy, block production, or finality.

## First supported scope
- Network: Arbitrum One (chain ID 42161) only.
- MVP: read-only RPC health, head-height comparison, gas-price/fee estimation, optional `eth_estimateGas`, and a ranked quote.
- No wallet connection, private keys, seed phrases, transaction signing, custody, automatic broadcast, bridge, token swap, or payment collection in this MVP.
- Public RPC URLs are configuration, not trusted facts. Operators must verify provider terms, rate limits, privacy policy and endpoint authenticity before use.

## Ranking model
Reject endpoints that fail chain-ID validation. Rank the remaining endpoints by:
1. RPC response latency (lower is better),
2. head lag versus the freshest responding endpoint (lower is better),
3. quote availability (fee estimate present),
4. estimated execution cost where a transaction call is supplied.

Do not rank a path as faster merely because it has a lower gas price. On Arbitrum One, the official transaction lifecycle documentation explains that the path to the Sequencer can affect arrival time, while ordering is governed by the chain's ordering policy and priority fee rules. A successful direct-sequencer response means admission to its queue, not inclusion in a block.

## Future monetization (not enabled)
A paid execution service could charge a clearly disclosed fixed or percentage service fee only after a user explicitly accepts a quote and a third-party solver/relayer fulfills the intent. The service must prove destination-chain delivery, refund on failure/timeout, disclose bridge/solver/counterparty risks, and use audited escrow or a regulated payment arrangement where required. No funds should be accepted before independent security review, legal review, and a tested refund path. Never imply the MVP currently earns fees.

## Release gates
- Unit tests and live read-only integration tests pass.
- Provider endpoints and chain ID are independently verified.
- Latency measurements are sampled over time; a single response is not a service-level guarantee.
- Security review of any signing, relaying, escrow or settlement code.
- User-facing quote discloses estimated vs guaranteed fields and all third-party fees.
- Explicit user approval for every transaction; no autonomous spending.

## Success metrics
- quote availability, p50/p95 RPC latency, endpoint head lag, fee-estimate error versus actual receipt, inclusion latency, failure rate, refund rate, and net revenue after provider/solver costs.
