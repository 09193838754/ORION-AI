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
