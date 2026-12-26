# AEGIS Chain workspace

This directory is reserved for the sovereign-chain implementation.

Current status: architecture preparation only; no node binary, genesis state, validator set, public RPC, explorer, token, or live network has been deployed.

Implementation target:
- Cosmos SDK application
- CometBFT consensus
- Cosmos EVM integration for EVM-compatible transactions

Before adding dependencies, select and pin a mutually compatible set of maintained upstream releases. Follow the design and release gates in [AEGIS Chain Blueprint](../docs/AEGIS_CHAIN_BLUEPRINT.md).

Do not put private keys, mnemonics, validator signing keys, or production secrets in this repository.