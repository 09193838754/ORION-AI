# AEGIS Lost Asset Intelligence — MVP

## Purpose
A read-only, evidence-first investigator for potentially misdirected, trapped, or otherwise difficult-to-recover crypto transfers. It produces investigation leads and recovery-route evidence; it does not claim that an inactive address is ownerless or that funds are abandoned.

## Legal and custody boundary
- Public blockchain data only; no seed phrases, private keys, wallet connection, signing, sweeping, bridging, or transaction submission.
- An unknown controller or inactive address is not proof of abandonment or company ownership.
- The company wallet may receive only an expressly agreed service fee or assets for which the company has independently documented legal title/authority. The original asset remains directed to its verified owner or an authorized recovery process.
- No automatic contact with alleged owners and no bulk outreach.

## MVP input
An operator-provided JSON list of candidate transfers. Each record includes a chain ID, transaction hash, asset contract (ERC-20), expected recipient, expected raw amount, and an operator-supplied case note. The first release is an evidence validator, not a chain-wide discovery crawler.

## MVP output
For each candidate: receipt status, chain match, matching ERC-20 Transfer log count, block number/hash, confirmation count, and a conservative triage label:
- `EVIDENCE_MATCHED_NEEDS_OWNERSHIP_REVIEW`
- `NO_MATCH_OR_INCOMPLETE_EVIDENCE`
- `RPC_OR_INPUT_ERROR`

A matching transfer proves only that the specified on-chain event was observed. It does not prove who controls the recipient, that the transfer was mistaken, that assets are recoverable, or that AEGIS has any right to them.

## Roadmap
1. Read-only transaction evidence validator for EVM networks.
2. Add bridge-specific message/status adapters using official public endpoints.
3. Add recovery-policy registry sourced from official exchange/wallet documentation, with dated citations and manual review.
4. Add privacy-preserving case workflow and owner-authorized recovery handoff.
5. Commercialize reporting/API services only after security, privacy, legal, and demand validation.

## Explicit non-goals
Private-key discovery, seed phrase guessing, exploiting dormant contracts, taking funds from inactive/unknown wallets, dusting, address poisoning, unauthorized access, and automated asset transfers.

## Validation status
Design specification only until the code, tests, and live read-only RPC behavior have been independently validated. No customer, recovered asset, or revenue is claimed.


## Bounded contract-recipient discovery

The experimental discovery mode scans only operator-selected ERC-20 contracts over a maximum 2,000-block interval. It queries `eth_getLogs` for Transfer events and checks recipient bytecode with `eth_getCode` at the event block. Contract recipients are review leads only: contracts often hold legitimate user funds, so this signal is not proof of a stuck asset, abandonment, recoverability, ownership, or company entitlement.

Example:
```bash
python lostasset_intelligence.py --rpc-url https://YOUR-READ-ONLY-EVM-RPC --chain-id 42161 --token-address 0xYOUR_TOKEN --scan-from-block 500000000 --scan-to-block 500000100 --out discovery-report.json
```

Limits: at most 2,000 blocks per run and 10 token contracts. Only the selected ERC-20 contracts are scanned; native assets, internal calls, bridges, and unknown tokens are outside scope. One RPC provider is used. No keys, wallet connection, signing, sweeping, or transaction submission.


## Bounded multi-network mode (experimental)

An operator may define up to five EVM networks in a JSON configuration. Each network entry must supply a unique `chain_id`, an HTTPS `rpc_url`, a bounded `from_block` / `to_block` range, and 1–10 explicit ERC-20 `token_addresses`. The 2,000-block limit applies separately to every network. A failed network is reported separately; the report intentionally omits RPC URLs because endpoint paths may contain credentials.

Example `networks.json` (replace all placeholders with independently verified values; do not commit provider credentials):
```json
{
  "networks": [
    {
      "chain_id": 42161,
      "rpc_url": "https://YOUR-ARBITRUM-READ-ONLY-RPC",
      "from_block": 500000000,
      "to_block": 500000050,
      "token_addresses": ["0xYOUR_VERIFIED_TOKEN_ADDRESS"]
    },
    {
      "chain_id": 137,
      "rpc_url": "https://YOUR-POLYGON-READ-ONLY-RPC",
      "from_block": 65000000,
      "to_block": 65000050,
      "token_addresses": ["0xYOUR_VERIFIED_TOKEN_ADDRESS"]
    }
  ]
}
```

Run:
```bash
python lostasset_intelligence.py --network-config networks.json --out multi-network-report.json
```

This is orchestration of small, operator-defined scans, not automatic network/token discovery or a complete cross-chain indexer. Use public, read-only endpoints; independently verify chain IDs and token contracts before scanning. The output remains investigative evidence only and cannot establish ownership, abandonment, recoverability, or company entitlement.


## Chain-specific token provenance registry

Multi-network scans now require a top-level `token_registry` array. Every scanned token must have an entry matching both its chain ID and contract address. Entries require a symbol, decimals (0–36), HTTPS provenance URL, and `checked_on` date in `YYYY-MM-DD` form. Duplicate chain/address entries are rejected; a token missing from the registry is blocked before any RPC call.

Example:
```json
{
  "token_registry": [
    {
      "chain_id": 42161,
      "address": "0xYOUR_VERIFIED_ARBITRUM_TOKEN",
      "symbol": "TOKEN",
      "decimals": 6,
      "source_url": "https://OFFICIAL-SOURCE/TOKEN-LIST",
      "checked_on": "2026-12-28"
    }
  ],
  "networks": [
    {
      "chain_id": 42161,
      "rpc_url": "https://YOUR-READ-ONLY-RPC",
      "from_block": 500000000,
      "to_block": 500000050,
      "token_addresses": ["0xYOUR_VERIFIED_ARBITRUM_TOKEN"]
    }
  ]
}
```

The registry is an operator-maintained audit trail, not an automatic authenticity oracle. The software validates structure and chain/address matching; it does not fetch or certify the provenance URL. Operators must verify token addresses against the chain's official project documentation or other authoritative source before adding them. Do not copy token addresses from untrusted lists.


## Importing token-list candidates (human approval required)

Use `token_registry_import.py` to fetch the CoinGecko token-list JSON over HTTPS and create a review file. The importer accepts only the exact host `tokens.coingecko.com` and rejects redirects to other hosts or to HTTP. The importer enforces a 5 MiB response limit, a 20-second timeout, duplicate-key rejection, a 10,000-entry cap, chain-ID filtering, address/symbol/decimal validation, and records the final HTTPS URL plus SHA-256 digest of the exact downloaded bytes.

Example (CoinGecko publishes chain-specific lists; its support documentation explains the chain slug and URL format):
```bash
python token_registry_import.py --url https://tokens.coingecko.com/arbitrum-one/all.json --chain-id 42161 --out arbitrum-candidates.json
```

**Nothing imported is approved.** Every entry is emitted with `approved: false` and `review_status: PENDING_HUMAN_VERIFICATION`. The multi-network scanner rejects entries unless an operator manually verifies the exact contract address against authoritative chain/project documentation, changes `approved` to `true`, and retains the source SHA-256 digest. The scanner validates the digest's format but does not independently fetch or verify the source file; the importer records the digest for audit comparison. A token-list listing alone is not proof of authenticity, ownership, lost funds, or recoverability.


### Importer network boundary

The importer restricts both the requested URL and the final redirect URL to the exact hostname `tokens.coingecko.com`, HTTPS, and the default HTTPS port. Arbitrary hosts, credentials in URLs, nonstandard ports, HTTP downgrade redirects, and cross-host HTTPS redirects are rejected. This reduces the risk of using the importer as a general-purpose URL fetcher. It does not prove that a token listed by CoinGecko is legitimate; human verification remains mandatory.
