# AEGIS HyperRoute — First Paid Pilot

## Honest offer

AEGIS HyperRoute is an early, non-custodial Arbitrum One routing-intelligence prototype. The current repository supports read-only RPC health checks, route comparison logic, and a prepaid-fee authorization policy. It does **not** yet submit transactions, collect fees, or provide a production routing API.

The first commercial engagement should therefore be a **limited integration-readiness pilot**, not a live transaction-execution service.

## Pilot scope

For one wallet, dApp, or relayer team:

1. Review the team's Arbitrum One RPC topology and configured endpoints.
2. Run or review a bounded read-only health-measurement session using endpoints the customer authorizes.
3. Run the new repeat-sample audit (`python -m hyperroute.route_audit`) against the customer's approved read RPC endpoints and produce a JSON evidence report covering median/p95 latency, success rate, head lag, endpoint errors, eligibility ranking, and measurement limitations.
4. Provide a technical integration checklist and a proposed safe rollout plan, including explicit boundaries between read-only route intelligence and transaction submission.
5. No private keys, seed phrases, custody, signing, transaction broadcast, or production access.

A customer must supply or approve the endpoints and any measurement access. No performance improvement is promised before measurement.

## Deliverables

- Timestamped JSON route-audit evidence file.
- Human-readable findings and route recommendation summary.
- Integration checklist and rollout risks.

The measurement is limited to the agreed sampling window and approved endpoints. It is not a continuous monitoring SLA.

## Commercial terms

- Pilot is paid in advance in an agreed cryptocurrency.
- Exact price, asset, network, payment address, delivery window, and refund terms must be agreed in writing before accepting payment.
- Payment is not considered received until independently verified on-chain.
- Do not accept funds until a verified payment destination and refund process are configured.
- Network gas is not included and is not an AEGIS fee.

## What must not be claimed

- No claim that AEGIS is production-ready.
- No claim of guaranteed faster inclusion, ordering, confirmation, or finality.
- No claim of 24/7 monitoring or uptime.
- No claim of existing customers, revenue, audits, or security certification.
- Arbitrum route selection can affect the path to the Sequencer, but cannot override Sequencer ordering policy or guarantee inclusion.

## Best initial customer profile

- Arbitrum wallet teams
- DeFi dApps with meaningful transaction volume
- Payment applications using Arbitrum
- Relayers and account-abstraction infrastructure teams

## Pilot conversion path

1. Obtain a written expression of interest.
2. Agree exact scope, price, payment asset/network, delivery, and refund terms.
3. Configure and independently verify the payment process.
4. Confirm payment on-chain.
5. Deliver the agreed report and integration recommendations.
6. Only after a separate security review, consider a live transaction-routing integration.

## Public project status

Repository: https://github.com/09193838754/ORION-AI
Development branch: aegis-hyperroute-mvp
Pull request: https://github.com/09193838754/ORION-AI/pull/1
