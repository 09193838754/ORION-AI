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

`rpc_dual_verifier.py` adds `verify_receipts_dual(...)`. It queries two separately configured HTTPS JSON-RPC endpoints and returns `DUAL_PROVIDER_CONFIRMED` only when both independently meet the configured confirmation threshold and agree on receipt block number and hash. Conflicting results become `PROVIDER_DISAGREEMENT`; incomplete evidence is never promoted to confirmed. Different URLs do not prove different operators or independent consensus. The mode remains read-only. Unit tests: `python -m unittest discover -s tests -v`. A confirmation threshold is not protocol finality. A matching transfer event does not prove DAO authorization, payer identity, or legal entitlement. Native-asset transfers and internal calls are not evaluated.

## 4. Guardian — safe health supervisor

Guardian compiles all modules, runs unit tests, refreshes the bounded opportunity scan, and writes `reports/guardian-health.json`. It marks the scan degraded when feeds report errors or warnings. It does not repair source code, merge, deploy, contact prospects, or access wallets.

Run:
```bash
python -m py_compile scanner.py proofflow.py intelligence.py ingest.py proofflow_release.py rpc_verifier.py rpc_dual_verifier.py guardian.py
python -m unittest discover -s tests -v
python guardian.py
```

Google Colab is manually launched and free sessions may disconnect; continuous 24/7 monitoring is not guaranteed.

## 5. Public Grant Review — report-first service

AEGIS can also produce a public-source evidence review for a DAO grant program without asking the buyer to install software or provide private data. The review maps governance authorization, reported allocation, onchain execution/transfer evidence where independently retrievable, recipient, and public deliverable/acceptance references. Every case is classified by evidence coverage, not by suspicion.

**Sample:** [Uniswap UAC Season 3 public grant disbursement review](docs/SAMPLE_PUBLIC_GRANT_REVIEW_UNISWAP_UAC_SEASON3.md). This is a preliminary desk-based report from published sources; it does not claim independent transaction-level reconciliation for every case.

## Safety and evidence limits

- Read-only. No wallet connection, custody, signing, transaction submission, bridging, or asset movement.
- ProofFlow's original CSV reconciliation is not live-chain verification; use the separate On-chain Verifier for ERC-20 receipt checks.
- `VERIFIED` in the original ProofFlow means supplied fields agree under deterministic comparison; it does not prove governance approval was legitimate.
- An on-chain transfer match is not proof that the transfer was authorized.
- `UNKNOWN` is not proof of non-payment. Exceptions are review items, not proof of misconduct.
- Not an audit opinion, legal/accounting/tax advice, security certification, or fraud guarantee.
- Use synthetic/public or sanitized data only. Never provide private keys, seed phrases, passwords, or personal data.

## Commercial pilot boundary

A first public-evidence pilot can cover one DAO/grant program, one reporting period, and up to 20 public disbursement cases, subject to source availability. Each case receives a source map, evidence classification, gap list, and reviewer workpaper. The separate private-data ProofFlow pilot can cover one reporting period, one network (initially Arbitrum One, chain ID 42161), and up to 100 authorization and 100 receipt rows. Scope, data handling, delivery, price, jurisdiction, contract, and payment method must be agreed in writing before real client data is processed. No customer, contract, or revenue is claimed unless independently confirmed.

Client-facing materials: [Product brief](docs/PRODUCT_BRIEF.md) · [Paid pilot offer](docs/COMMERCIAL_PILOT.md) · [Pilot FAQ](docs/PILOT_FAQ.md) · [Introductory email](docs/OUTREACH_EMAIL.md).

## 6. Browser Demo — client-side ProofFlow workbench

Open [product/index.html](product/index.html) in a modern browser or serve this folder over HTTPS. The demo reads CSV/JSON files in the browser tab, runs deterministic matching, and downloads a JSON report, Markdown workpaper, and SHA-256 fingerprints of the input text. It has no upload endpoint, external scripts, wallet connection, or RPC calls.

Use **synthetic data only** in the public demo. The browser workbench is a demonstration, not a secure client intake portal or a hosted production service. See [browser demo guide](product/README.md).

Commercial pack: [Sales one-pager](docs/SALES_ONE_PAGER.md) · [Paid pilot scope](docs/COMMERCIAL_PILOT.md) · [Quote template](docs/QUOTE_TEMPLATE.md) · [Product brief](docs/PRODUCT_BRIEF.md).


## 4. Company Operating System — commercial execution

AEGIS now documents a company-level operating model: one beachhead product, buyer profile, pilot boundary, evidence-led sales workflow, approval gates, compliance controls, scorecard definitions, 30-day validation plan, and go/no-go criteria.

See [AEGIS Company Operating System v1](docs/AEGIS_COMPANY_OPERATING_SYSTEM_V1.md).

The first commercial offer is a supervised ProofFlow pilot. This is an early-stage MVP: no hosted SaaS, no 24/7 service claim, and no confirmed customer or revenue is implied. The company operating database is maintained in the private Supabase schema `aegis_ops`.


Commercial execution: [AEGIS ProofFlow Commercial Launch System v1](docs/AEGIS_PROOFFLOW_COMMERCIAL_LAUNCH_SYSTEM_V1.md) — a 14-day buyer-validation experiment, target-account hypotheses, delivery gates, and evidence-based unit economics. Targets are hypotheses, not claimed results.
