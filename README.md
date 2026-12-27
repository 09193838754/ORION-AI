# AEGIS — Blockchain Opportunity Radar + ProofFlow

AEGIS is a read-only blockchain evidence and opportunity-intelligence toolkit. It is an early-stage MVP, not an independent blockchain network or a hosted 24/7 service.

## 1. OmniScan — public opportunity research

OmniScan searches public bounty/grant feeds (Immunefi and RFPsear.ch) plus GitHub issues for blockchain/Web3 bounty, grant, bug-bounty, audit-contest, retroactive-grant and hackathon opportunities. It deduplicates leads, filters closed issues, extracts only explicitly stated rewards, and ranks evidence quality and freshness.

Run:
```bash
python scanner.py --out reports
```

A lead is not proof of funding, eligibility, or payment. Verify the sponsor, official terms, deadline, acceptance criteria, eligibility, and payout method before doing work. Coverage is partial public-feed coverage; it does not scan every chain, airdrop, or DeFi protocol.

## 2. ProofFlow — DAO payment evidence reconciliation

ProofFlow compares sanitized, operator-supplied authorization and receipt exports. It flags exact matches, mismatches, duplicates, missing receipts, and receipts without a matching authorization. The triage layer is deterministic and explainable.

Create a complete JSON + Markdown report package:
```bash
python proofflow_release.py \
  --authorizations examples/proofflow_authorizations.csv \
  --receipts examples/proofflow_receipts.csv \
  --out-dir aegis-proof-package
```

The output contains `report.json`, `report.md`, and `SHA256SUMS.txt`.

## 3. On-chain Verifier — configurable EVM receipt check

The read-only verifier checks a supplied ERC-20 payment claim against a configured EVM JSON-RPC endpoint. It confirms chain ID, retrieves the transaction receipt, checks successful execution, matches token / recipient / raw amount and optional sender, compares the receipt block hash with the block currently returned at that height, and measures confirmations against a configurable threshold. Arbitrum One is the default; other EVM networks can be selected by supplying their chain ID and a matching HTTPS RPC endpoint. The threshold is an operational policy, not a protocol-finality guarantee.

Input JSON is an array of records with `tx_hash`, `token_address`, `recipient`, and `amount_raw`:
```bash
python rpc_verifier.py --receipts receipts.json --min-confirmations 12 --out onchain-verification.json

# Example: Polygon PoS (chain ID 137); use a trusted Polygon HTTPS RPC endpoint
python rpc_verifier.py --receipts receipts.json --chain-id 137 --rpc-url https://YOUR-POLYGON-RPC
```

The default endpoint is the public Arbitrum One RPC at `https://arb1.arbitrum.io/rpc`. An alternative HTTPS endpoint can be passed with `--rpc-url`. Do not put credentials in the URL. The verifier never requests wallet access or signs/submits transactions.

The verifier supports EVM-compatible networks that expose standard JSON-RPC receipts and ERC-20 Transfer logs; it does not automatically discover networks or validate token registries. Possible single-provider outcomes include `CONFIRMATION_THRESHOLD_MET`, `PENDING_CONFIRMATIONS`, `REORG_DETECTED`, `MISMATCH_ONCHAIN`, `FAILED_ONCHAIN`, `UNKNOWN`, `RPC_ERROR`, and `NOT_EVALUABLE`. Block-hash consistency in single-provider mode is checked against that same provider.

### Optional dual-provider corroboration

`rpc_dual_verifier.py` adds `verify_receipts_dual(...)`. It queries two separately configured HTTPS JSON-RPC endpoints and returns `DUAL_ENDPOINT_CONFIRMED` only when both configured endpoints meet the confirmation threshold and agree on receipt block number and hash. This is endpoint agreement, not proof of independent providers or consensus. Conflicting results become `PROVIDER_DISAGREEMENT`; incomplete evidence is never promoted to confirmed. Different URLs do not prove different operators or independent consensus. The mode remains read-only. Unit tests: `python -m unittest discover -s tests -v`. A confirmation threshold is not protocol finality. A matching transfer event does not prove DAO authorization, payer identity, or legal entitlement. Native-asset transfers and internal calls are not evaluated.

## 4. Guardian — safe health supervisor

Guardian compiles all modules, runs unit tests, refreshes the bounded opportunity scan, and writes `reports/guardian-health.json`. It marks the scan degraded when feeds report errors or warnings. It does not repair source code, merge, deploy, contact prospects, or access wallets.

Run:
```bash
python -m py_compile scanner.py proofflow.py intelligence.py ingest.py proofflow_release.py rpc_verifier.py rpc_dual_verifier.py guardian.py
python -m unittest discover -s tests -v
python guardian.py
```

Google Colab is manually launched and free sessions may disconnect; continuous 24/7 monitoring is not guaranteed.

## Safety and evidence limits

- Read-only. No wallet connection, custody, signing, transaction submission, bridging, or asset movement.
- ProofFlow's original CSV reconciliation is not live-chain verification; use the separate On-chain Verifier for ERC-20 receipt checks.
- `VERIFIED` in the original ProofFlow means supplied fields agree under deterministic comparison; it does not prove governance approval was legitimate.
- An on-chain transfer match is not proof that the transfer was authorized.
- `UNKNOWN` is not proof of non-payment. Exceptions are review items, not proof of misconduct.
- Not an audit opinion, legal/accounting/tax advice, security certification, or fraud guarantee.
- Use synthetic/public or sanitized data only. Never provide private keys, seed phrases, passwords, or personal data.

## Commercial pilot boundary

A first evaluation can cover one reporting period, one network (initially Arbitrum One, chain ID 42161), and up to 100 authorization and 100 receipt rows. Customer supplies sanitized exports; AEGIS returns reconciliation and verification workpapers. Scope, data handling, delivery, price, and payment method must be agreed in writing before real client data is processed. No customer, contract, or revenue is claimed unless independently confirmed.

Client-facing materials: [Product brief](docs/PRODUCT_BRIEF.md) · [Proposed pilot scope](docs/COMMERCIAL_PILOT.md) · [Pilot FAQ](docs/PILOT_FAQ.md) · [Introductory email](docs/OUTREACH_EMAIL.md) · [Operator quick guide](docs/OPERATOR_QUICK_GUIDE.md). Paid-pilot intake remains closed pending release validation.


## 4. Lost Asset Intelligence — read-only transfer evidence triage

This experimental module checks operator-supplied EVM ERC-20 transaction candidates against a read-only HTTPS JSON-RPC endpoint. It verifies chain ID, transaction receipt status, and an exact token/recipient/raw-amount Transfer log match, then reports block and confirmation evidence.

Run:
```bash
python lostasset_intelligence.py --input candidates.json --rpc-url https://YOUR-READ-ONLY-EVM-RPC --min-confirmations 12 --out lostasset-report.json
```

Input is a JSON array containing `chain_id`, `tx_hash`, `token_address`, `recipient`, and `amount_raw` per candidate. See `LOST_ASSET_INTELLIGENCE.md`.

**Critical limitation:** this is not a chain-wide wallet scanner and does not determine who owns an address, whether a transfer was mistaken, whether assets are recoverable or abandoned, or whether the company is entitled to them. It does not access wallets, use keys, sign, sweep, bridge, or submit transactions. A matching event is an investigation lead only; ownership and any recovery route require separate verification.


### Bounded public-chain discovery (experimental)

The module also supports a narrowly bounded scan of explicitly supplied ERC-20 token contracts. It checks `Transfer` logs over at most 2,000 blocks, then checks whether each recipient had contract bytecode at the event block. This produces `CONTRACT_RECIPIENT_REVIEW_LEAD` records only; smart contracts routinely custody legitimate assets, so these are not classified as lost, abandoned, recoverable, or company-owned.

Example:
```bash
python lostasset_intelligence.py --rpc-url https://YOUR-READ-ONLY-EVM-RPC --chain-id 42161 --token-address 0xYOUR_TOKEN --scan-from-block 500000000 --scan-to-block 500000100 --out discovery-report.json
```
Repeat `--token-address` for up to 10 token contracts. Use small ranges and respect provider rate limits. The scan is not a full-chain or all-token indexer.


Multi-network bounded mode (up to 5 operator-configured EVM networks):
```bash
python lostasset_intelligence.py --network-config networks.json --out multi-network-report.json
```
Each network has its own HTTPS read-only RPC, verified chain ID, explicit token list and maximum 2,000-block range. See [Lost Asset Intelligence design](LOST_ASSET_INTELLIGENCE.md). This is not a full-chain indexer and does not infer ownership or authorize asset transfers.


Multi-network scans require a chain-specific `token_registry` entry for every selected token. The registry records symbol, decimals, HTTPS provenance URL and review date; it is an operator-maintained audit trail, not automatic token verification. Unregistered tokens are blocked. See [the Lost Asset Intelligence design](LOST_ASSET_INTELLIGENCE.md) for the JSON format.


### Token-list candidate import

The experimental `token_registry_import.py` utility can import a chain-filtered HTTPS token list into an audit-friendly candidate file. Imported entries are always pending and unapproved. The scanner requires explicit human approval plus the source SHA-256 digest; see [Lost Asset Intelligence](LOST_ASSET_INTELLIGENCE.md). The importer does not certify token authenticity or identify lost funds.
