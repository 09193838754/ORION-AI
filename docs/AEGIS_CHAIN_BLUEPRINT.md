# AEGIS Chain — Architecture Blueprint (Proposal)

Status: design/devnet preparation only. This document does not claim that a blockchain is running, secure, decentralized, or ready to accept funds.

## 1. Product decision

AEGIS becomes a sovereign, EVM-compatible proof-of-stake application blockchain. It is not a new cryptographic protocol written from scratch. The initial implementation should compose audited, maintained upstream components:
- Cosmos SDK for application state, modules, accounts, staking, governance, and fee handling.
- CometBFT for Byzantine-fault-tolerant consensus and block production.
- Cosmos EVM for Ethereum-compatible accounts, transactions, JSON-RPC, and Solidity contracts, subject to a version-compatibility and maintenance review before pinning dependencies.

The exact upstream versions must be selected together from currently supported releases and pinned in the implementation. Do not mix incompatible versions or copy unreviewed consensus code.

## 2. Network phases

1. Local devnet: one local validator, disposable test tokens, deterministic genesis, no real assets, no public RPC promise.
2. Private multi-validator testnet: at least four independently operated validators, documented validator onboarding, restart/recovery drills, state-sync/snapshot tests, monitoring, and adversarial testing.
3. Public testnet: public faucet with rate limits, explorer, wallet/RPC instructions, chain ID distinct from production, and no expectation of token value.
4. Mainnet review: only after independent security audit, economic/validator decentralization review, legal review, incident response, backup/recovery, monitoring, and a public launch checklist. Mainnet is not authorized by this design document.

A single validator is useful for development but is not decentralized and provides no meaningful Byzantine fault tolerance against its own operator.

## 3. Initial chain identity (devnet placeholders)

- Human name: AEGIS Chain
- Devnet chain ID: `aegis-devnet-1`
- Native asset ticker: `AEGIS` (test-only until governance and legal review)
- Base fee denomination: `uaegis` (provisional; 1 AEGIS = 1,000,000 uaegis only if six decimals are retained)
- EVM compatibility: required
- Production chain ID, token supply, inflation, validator bond, minimum gas price, fee split, and governance thresholds: deliberately unset pending economic/security design.

Never reuse the devnet chain ID for a public testnet or mainnet. Never market test tokens as investments or promise appreciation.

## 4. Native transaction-fee model

The chain may collect protocol transaction fees in its native denomination. This is different from the earlier HyperRoute service fee.

For the first devnet: use test tokens only; enable normal transaction fee accounting; do not create a revenue wallet or distribute real value; do not add a hidden surcharge or change a user's signed transaction; expose the fee estimate before signing.

For a future production network, protocol fees must be specified transparently. A proposed split (validator rewards, community treasury, and protocol maintenance) must be simulated and approved through governance before mainnet. No fee income exists until a live network has independent users paying real fees.

## 5. Security and decentralization requirements

- Use upstream consensus and cryptography; do not invent signatures, hashing, key derivation, or consensus.
- Validator keys stay with validator operators; never collect seed phrases or private keys.
- Use hardware-backed or well-managed signing where supported, key rotation, sentry architecture, firewalling, and documented slashing/recovery procedures.
- Define genesis authority, validator admission, staking/slashing, unbonding, governance, emergency upgrades, and chain halt/restart procedures before public testnet.
- Reproduce builds, pin dependencies, publish checksums, and run static analysis, unit/integration tests, fuzzing, and independent audits.
- EVM precompiles and bridges are disabled until individually reviewed. No custom bridge or custody service in the MVP.
- Provide independent RPC/indexer/explorer infrastructure; do not present one operator's endpoint as decentralized access.

## 6. MVP scope

Required first: reproducible local chain startup and deterministic genesis; native account creation and signed test transactions; native fee deduction in test denomination; block production and queryable block/transaction receipts; EVM JSON-RPC and a basic Solidity contract deployment/interaction test; restart/recovery and state consistency tests; a minimal explorer/indexer or documented standard tooling.

Deferred: bridges and cross-chain transfers; custom consensus; AI-based validator selection or transaction ordering; fee revenue distribution; mainnet tokenomics; production paymaster, account abstraction, or custody; claims of higher throughput or lower fees before benchmark evidence.

## 7. Relationship to existing AEGIS work

The existing HyperRoute and Intent-to-Evidence code is retained as optional application/service-layer work. It does not become consensus code. In a later phase it may provide route telemetry, provider discovery, and wallet/dApp integrations for AEGIS Chain, but must not be allowed to influence consensus validity or reorder blocks.

## 8. Go/no-go gates

Do not launch a public network or accept customer funds until upstream versions and maintenance status are verified and pinned; four or more independent validators pass fault/restart drills; chain ID, genesis, fee rules, token supply, governance, and validator economics are reviewed; security audit and critical-finding remediation are complete; explorer, RPC, monitoring, backups, incident response, and upgrade procedures are operational; legal/compliance review is complete for the intended jurisdictions; users can independently verify transactions and fees.

## 9. Resource reality

A local devnet can be developed without buying a server, but a public, reliable, decentralized network cannot be honestly promised with zero infrastructure budget. GitHub source code alone is not a running blockchain. Public validators, RPC, indexing, monitoring, security review, and community adoption require independent operators and resources.