# AEGIS cloud participation — safe MVP boundary

## What is implemented

- A consent-gated worker registration policy.
- Provider-terms permission is required independently of device-owner consent.
- Current worker algorithm allowlist is `rx/0`; CPU share is capped at 80% by policy.
- A reference in-memory ledger rejects unaccepted/duplicate shares.
- Confirmed pool payouts can be allocated proportionally to accepted share difficulty.
- Duplicate payout identifiers are rejected.

## What is not implemented or deployed

This is **not yet a cloud mining network**. It does not create cloud instances,
discover volunteer machines, open a public coordinator endpoint, authenticate
remote workers, distribute jobs, collect Stratum shares, verify blockchain
transactions, or transfer payouts. The ledger is in-memory and is not suitable
for production accounting. No cloud provider has been selected or authorized,
and no instances are provisioned.

## Required production stages

1. Select a provider whose written terms explicitly permit cryptocurrency mining.
2. Deploy a coordinator with durable PostgreSQL storage, TLS, per-node credentials,
   signed heartbeats, replay protection, rate limits, and auditable revocation.
3. Build a node agent that requires interactive owner opt-in, displays CPU/RAM/network
   use, has a local stop control, and enforces hard CPU/memory/time limits.
4. Integrate a pinned, verified XMRig release for RandomX; validate pool protocol
   compatibility and record only pool-accepted shares.
5. Verify each pool payout against the pool's public account history before ledger
   allocation. Never count estimated rewards, rejected shares, or deposits.
6. Run a small pilot, compare actual payout with measured electricity/cloud cost,
   and disable nodes with negative net contribution.

## Security and commercial rules

- No hidden mining, persistence, or execution on third-party devices.
- No use of GitHub Actions, Colab, or free notebook runtimes as mining capacity.
- No participant deposits, recruitment commissions, or guaranteed returns.
- Never collect seed phrases or private keys. Workers need only the public pool
  account/wallet configuration appropriate to the pool.
- The 100 virtual scheduler slots are scheduling slots, not 100 physical cores.

## Reference accounting caveat

`CloudNetworkLedger.allocate_confirmed_payout` trusts the caller to verify the
pool payout externally. It does not independently prove a blockchain payment.
The current ledger is process-local and loses state on restart; do not use it to
hold funds or settle real participants.
