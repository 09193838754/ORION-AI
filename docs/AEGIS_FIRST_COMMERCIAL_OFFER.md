# AEGIS Mesh — first commercial offer (MVP)

## Product
**Multi-chain Infrastructure Health Snapshot** — a read-only, evidence-backed operational report for teams running dApps, wallets, RPC services, indexers, and blockchain integrations.

## Customer problem
A team may need a quick independent view of whether its public RPC endpoints are responding, whether they report the expected chain ID, how far the latest block has advanced, what the latest block contains, and what gas-price snapshot was observed. This MVP provides a timestamped snapshot, not an SLA or a guarantee of network health.

## Deliverables
For an agreed list of networks and observation window:
- JSON and CSV telemetry
- RPC availability and latency observations
- reported chain ID and expected-chain-ID comparison
- latest block number and latest-block transaction count
- gas-price/base-fee snapshot where exposed
- SHA-256 evidence hash and a service ID
- short human-readable findings and limitations

## Pilot offer
Start with one clearly scoped sample report for a prospective customer. Do not promise continuous monitoring, uptime guarantees, incident response, validator operation, or automated transaction execution. Quote a fee only after agreeing the network list, observation window, delivery format, and support scope.

## Payment and revenue controls
- Do not ask for a wallet seed phrase or private key.
- Do not accept payment until the customer has accepted the scope and fee.
- Do not claim a sale based on a generated report or verbal interest.
- Mark revenue only after the service has been delivered and payment is independently verified.
- Calculate net profit as verified receipts minus actual operating and delivery costs.
- Record chain, transaction hash/payment reference, amount, asset, timestamp, and customer-approved service ID. Do not publish customer identity or payment details without permission.

## What this MVP is not
It is not the AEGIS sovereign blockchain, a 24/7 monitoring service, a validator network, a security audit, or a guaranteed source of income. Colab sessions can terminate and free compute is limited. The current notebook is a manual, read-only demonstration and must be run and reviewed before any customer delivery.

## Acceptance criteria before selling
1. Run the notebook successfully on the agreed networks on at least three separate sessions.
2. Check chain IDs against authoritative network documentation.
3. Validate timestamps, null/error handling, retry behavior, and evidence-hash reproducibility.
4. Have a human review the report for accuracy.
5. Obtain explicit customer acceptance of scope and limitations.
6. Deliver the report and independently verify payment before recording revenue.
