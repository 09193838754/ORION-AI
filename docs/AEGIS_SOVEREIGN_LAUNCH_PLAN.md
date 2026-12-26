# AEGIS Sovereign Chain — Launch Specification

Status: implementation specification; **not a live network**.

## Mission

Build AEGIS as an independent, EVM-compatible proof-of-stake blockchain with a small, auditable core. AEGIS must not be presented as a bridge, exchange, validator service, or revenue-producing network until those components are deployed and independently verified.

## Architecture decision

- Application framework: upstream Cosmos SDK modules, pinned to a mutually compatible release.
- Consensus: CometBFT; no custom consensus or cryptography.
- EVM: Cosmos EVM, preserving Ethereum JSON-RPC and Solidity compatibility.
- Execution model: deterministic state transitions; validators independently execute and commit blocks.
- Initial scope: bank, staking, slashing, governance, EVM, fee market, and a minimal AEGIS service-receipt module only after the base chain is stable.
- Cross-chain layer: read-only adapters first. No custom bridge, custody, automatic signing, or asset transfer in v1.

## Network identities

| Network | Chain ID | Purpose |
|---|---|---|
| Local development | `aegis-local-1` | Single-node developer tests; disposable state |
| Private testnet | `aegis-testnet-1` | Four or more independently operated validators |
| Public testnet | `aegis-testnet-1` | Public RPC, explorer, faucet and adversarial testing |
| Mainnet | Not assigned | Reserved until security, governance and operations gates pass |

No production token supply, ticker, price, or validator reward is defined by this document. Those require a separate public economic proposal and review.

## Performance and safety principles

1. Prefer a measured, conservative block gas limit over unsupported TPS claims.
2. Publish block time, finality observations, RPC latency and missed-block metrics from real telemetry.
3. Keep validator keys outside the application and never commit keys, mnemonics, genesis private material, or secrets.
4. Require reproducible builds, pinned dependencies, software bill of materials, and signed release artifacts.
5. Require state-sync/snapshot recovery drills, validator restart drills, monitoring and incident procedures.
6. Do not enable protocol fees for a service until its price, recipient, refund/error policy and user consent are explicit.
7. Do not treat testnet tokens or testnet fee events as revenue.

## Staged launch gates

### Gate 0 — reproducible local chain
- Build a dedicated AEGIS binary from pinned upstream Cosmos EVM sources plus reviewed AEGIS modules.
- Generate deterministic local genesis using documented parameters.
- Start one local validator and verify CometBFT block production and EVM JSON-RPC.
- Exercise account creation, transfer, Solidity deployment, contract call, restart and state persistence.
- Run unit, integration, lint, vulnerability and reproducible-build checks.

### Gate 1 — private multi-validator testnet
- At least four validators controlled by independent operators.
- Separate machines and keys; no shared signing key.
- Verify peer discovery, block production, downtime/slashing behavior, restart and recovery.
- Publish genesis, checksums, node instructions and monitoring dashboards.

### Gate 2 — public testnet
- Redundant public RPC endpoints, explorer, faucet with rate limits, status page and public documentation.
- External security review and a public bug-reporting process.
- Load, spam, chain-halting and recovery tests.
- Clearly label all assets as valueless test tokens.

### Gate 3 — mainnet readiness
- Independent security audit with findings remediated.
- Published token economics, validator distribution, governance, treasury controls and upgrade policy.
- Legal review, incident response, key management and sustainable infrastructure funding.
- Public launch approval and a documented genesis ceremony.

## Revenue model (not yet enabled)

Potential revenue must come from an actual, disclosed service: e.g. verified infrastructure monitoring, proof-of-service receipts, or optional application-level service fees. Base-chain gas fees are paid to validators according to the final chain economics; they are not automatically AEGIS treasury income. No fee is active merely because a fee contract or UI exists.

For every paid service, retain:
- unique service ID;
- scope and price accepted before execution;
- evidence hash and delivery status;
- payment transaction and chain;
- provider, protocol fee and net amount;
- refund/dispute state.

## Current blockers

- GitHub Actions has previously been disabled for this account; therefore a workflow file alone does not run or provide a persistent validator.
- A GitHub-hosted CI runner is ephemeral and cannot serve as a production validator.
- A public network requires independently operated, always-on validator infrastructure and reliable RPC.
- No mainnet deployment, validator set, public RPC, token, paying customer or verified revenue is claimed.

## Immediate engineering sequence

1. Pin a compatible Cosmos SDK / CometBFT / Cosmos EVM release matrix from upstream release metadata.
2. Create the AEGIS application fork and reproducible build pipeline.
3. Implement and test local genesis + one-validator devnet.
4. Add EVM JSON-RPC and basic chain telemetry.
5. Add the AEGIS service-receipt module only after base-chain invariants pass.
6. Proceed to private testnet only when four independent operators and monitoring are available.

## Definition of done

AEGIS is an independent devnet only after a dedicated AEGIS binary starts from AEGIS genesis and produces blocks with the AEGIS chain ID. It is a public testnet only after independent validators and public endpoints are verifiably operating. It is mainnet only after all Gate 3 requirements pass. A website, mock dashboard, upstream reference node, or successful CI test is not a launched independent blockchain.
