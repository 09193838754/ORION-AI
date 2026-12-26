# AEGIS fee-contract prototype

This is a test-only EVM contract prototype for explicit service payments on a future AEGIS EVM network. It is not the chain's native gas-fee module and does not imply a deployed network or revenue.

Run tests with Foundry using: forge test -vv

The contract sends provider and protocol shares immediately, caps the protocol share at 5%, rejects duplicate service IDs and emits an evidence-hash receipt. Do not deploy against real funds before independent audit and governance approval.
