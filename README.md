# AEGIS HyperRoute

AEGIS HyperRoute is an early, non-custodial Arbitrum One transaction-path intelligence prototype.

## Current MVP scope

- Arbitrum One only (chain ID 42161).
- Read-only RPC endpoint health checks and route comparison logic.
- Repeated-sample route audit with median/p95 latency, success rate, head lag, and deterministic eligibility ranking (`python -m hyperroute.route_audit`).
- Measures response latency, block-head freshness, and gas-price availability.
- Uses policy gates to reject wrong-chain, stale, slow, or unreliable routes.
- Includes a prepaid-fee authorization policy module and tests.
- Includes an Intent-to-Evidence provider market: validates competing RPC/Bundler/Paymaster-style offers against customer limits and ranks eligible offers transparently (`hyperroute.intent_market`).

## Important limits

This repository is **not a production transaction-routing service**. It does not currently:
- sign, broadcast, or execute user transactions;
- accept or custody customer funds;
- generate payment invoices or verify on-chain customer payments;
- run a production 24/7 service or provide an SLA;
- guarantee faster inclusion, ordering, confirmation, or finality.

Never provide seed phrases or private keys. Any future transaction execution requires separate user approval, a reviewed executor, independent receipt verification, persistent idempotency, and a tested refund process.

On Arbitrum, a submission path can affect how a transaction reaches the Sequencer, but it cannot override Sequencer ordering policy or guarantee inclusion. See the [official transaction lifecycle documentation](https://docs.arbitrum.io/how-arbitrum-works/deep-dives/transaction-lifecycle).

## First commercial path

The first proposed engagement is a limited, paid **integration-readiness pilot** for an Arbitrum wallet, dApp, payment app, or relayer team:
1. Review customer-authorized RPC endpoints.
2. Run or review a bounded read-only health-measurement session.
3. Deliver an evidence-based route-health report and integration recommendations.

The pilot is not live transaction execution. Exact scope, price, payment asset/network, delivery terms, and refund terms must be agreed in writing before accepting payment. Do not accept funds until a verified payment destination and refund process are configured.

See [the first paid pilot offer](sales/HYPERROUTE_FIRST_PAID_PILOT.md).

## Development

Branch: `aegis-hyperroute-mvp`

Open pull request: https://github.com/09193838754/ORION-AI/pull/1

Run the provider-market decision tests:

```bash
python -m unittest discover -s tests -p 'test_intent_market.py'
```

The Intent-to-Evidence engine is currently a deterministic decision prototype. It does not authenticate providers, verify signatures/evidence, escrow funds, or execute transactions. See [the architecture note](docs/AEGIS_INTENT_TO_EVIDENCE_MARKET.md).

Generate a bounded read-only route audit (no transaction signing or broadcasting):

```bash
python -m hyperroute.route_audit --rpc https://arb1.arbitrum.io/rpc --samples 5 --interval 1 --out hyperroute-route-audit.json
```

To compare multiple customer-authorized read RPCs, repeat `--rpc` for each endpoint. The report is a measurement of that sampling window, not an SLA or a guarantee of transaction inclusion.

Run tests locally with:

```bash
python -m unittest discover -s tests
```

A successful local test run does not establish production readiness. Live endpoint measurements, load testing, security review, payment verification, and executor review remain separate release gates.
