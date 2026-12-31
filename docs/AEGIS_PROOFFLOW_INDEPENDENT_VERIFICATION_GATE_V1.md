# AEGIS ProofFlow — Independent Chain Verification Gate v1

**Prepared:** 2027-01-01  
**Status:** Engineering specification / implementation plan — NOT deployed  
**Applies to:** Customer-facing ProofFlow exports  
**Purpose:** Prevent internal database completeness checks from being described as independent blockchain verification.

## 1. Release rule

A candidate may be labelled `INDEPENDENTLY_VERIFIED` only after every required field has been independently retrieved from a trusted chain source and all validation checks below pass. Internal database fields, ingestion metadata, cached explorer labels and SHA-256 hashes are not independent chain evidence.

If any mandatory check is unavailable, conflicting, stale or ambiguous, the candidate remains `PENDING`, `PARTIAL` or `UNKNOWN`. Never silently downgrade a failed check into a pass.

## 2. Verification input contract

Each candidate should provide:
- canonical chain identifier (CAIP-2 where available) and expected network name;
- transaction hash;
- expected block number and, when available, block hash;
- transaction type: native transfer, ERC-20 transfer event, or explicitly supported event type;
- expected contract address and event signature for token/event records;
- expected token contract, raw integer amount and token decimals when applicable;
- expected sender/recipient only when lawfully supplied and necessary;
- source record ID and matching-rule version.

Symbols and display names are descriptive only. Token identity must use chain ID plus contract address. Amount comparisons must use raw integer units before decimal formatting.

## 3. Independent retrieval

For each chain:
1. Query a configured RPC endpoint directly for chain identity (chain ID/genesis or a trusted network fingerprint).
2. Retrieve the transaction by hash.
3. Retrieve its receipt.
4. Retrieve the referenced block by number and record block hash, timestamp and parent hash.
5. Where possible, query a second independent RPC provider or explorer API and compare critical fields.
6. Record provider name, endpoint class (never the secret URL), retrieval time, response status and normalized evidence digest.

A successful HTTP response alone is not a verification result. A missing transaction, missing receipt, provider disagreement or unsupported RPC method must be recorded explicitly.

## 4. Transaction and receipt checks

Mandatory checks:
- transaction hash returned by RPC equals the requested hash;
- receipt transaction hash equals the requested hash;
- transaction and receipt block numbers agree;
- receipt block hash equals the fetched block hash;
- receipt status indicates success;
- transaction is included in the expected chain;
- block is sufficiently confirmed under the chain-specific finality policy;
- transaction is not known to be orphaned or replaced by a reorganization.

A receipt with failed status is not a successful payout. It may still be retained as evidence of a failed attempt.

## 5. Event-specific checks

### Native transfers
- Validate transaction value as an integer in native base units.
- Do not infer a recipient payout from internal traces unless the trace source and method are explicitly supported and independently validated.
- Distinguish transaction value from gas fees and contract call value.

### ERC-20 Transfer events
- Validate emitting contract address against the expected token contract.
- Validate the event topic/signature for Transfer.
- Decode indexed from/to addresses and data amount from the raw log.
- Validate log transaction hash, block number, block hash and log index against the receipt.
- Compare raw integer amount; normalize with independently sourced token decimals only after recording the raw amount.
- Handle fee-on-transfer, rebasing, bridge-wrapped and non-standard tokens as special cases; do not assume nominal transfer equals beneficiary net receipt.

### Other events / swaps / bridges
- Unsupported event types must remain `UNSUPPORTED` or `UNKNOWN` until a reviewed decoder and test fixture exist.
- Do not interpret a swap, bridge message, internal call or protocol event as a grant payout merely because a token moved.

## 6. Reorganizations and finality

Finality policy must be chain-specific and versioned. Record:
- observed block number/hash;
- confirmation depth or finalized status;
- policy identifier and threshold;
- verification timestamp.

If the block hash changes, the candidate must be invalidated and rechecked. A recent event below the configured finality threshold remains `PENDING_FINALITY`, not independently verified.

## 7. Valuation separation

Chain verification and USD valuation are separate dimensions:
- Chain verification establishes transaction/event facts only.
- Valuation requires a named price source, quote asset, timestamp, token decimals, methodology and stale-price threshold.
- Missing or unreliable valuation must not fail the chain fact check, but USD fields must remain null/unknown.
- Observed transfer value must never be labelled revenue, profit, loss, grant impact or recoverable assets without separate evidence and methodology.

## 8. Required output fields

For each verification attempt, store/export:
- candidate ID and evidence key;
- chain ID and network;
- transaction hash, block number/hash, timestamp and receipt status;
- event type, contract address, log index and raw amount where applicable;
- provider identifiers and retrieval timestamps;
- independent provider agreement status;
- finality policy and status;
- per-check result and machine-readable reason code;
- verification software version and configuration hash;
- canonical evidence JSON and SHA-256 digest;
- overall verification state and human-review flag.

Never include RPC credentials, API keys, private keys or full secret endpoint URLs in logs or exports.

## 9. State machine

- `NOT_CHECKED`: no independent retrieval attempted.
- `PENDING`: source unavailable, rate-limited or retryable.
- `PENDING_FINALITY`: transaction is present but finality threshold not reached.
- `VERIFIED`: all mandatory checks pass under the configured policy.
- `CONFLICT`: independent sources disagree on a critical field.
- `FAILED`: transaction/receipt/event fails a mandatory check.
- `UNSUPPORTED`: event type or chain behavior is not covered.
- `UNKNOWN`: evidence is insufficient to determine the result.

Only `VERIFIED` may be described as independently chain-verified, and even then it is not an audit opinion, authorization validation, identity proof, sanctions clearance or proof of profit.

## 10. Test matrix required before release

1. Valid successful native transfer.
2. Valid ERC-20 Transfer event with correct token contract.
3. Wrong chain ID.
4. Transaction hash mismatch.
5. Missing transaction or receipt.
6. Failed receipt status.
7. Receipt/block hash mismatch.
8. Wrong token contract or event signature.
9. Wrong log index / malformed event data.
10. Decimal mismatch and large raw integer amount.
11. RPC provider disagreement.
12. Rate limit / timeout / malformed provider response.
13. Reorg or block hash change.
14. Pending finality.
15. Unsupported token behavior or event type.
16. Duplicate candidate references to one transaction/log.
17. USD price unavailable or stale while chain facts remain valid.

All fixtures must be synthetic and clearly marked. No real-customer data should be used in unit tests.

## 11. Safe rollout

- Implement in a separate feature branch or isolated module.
- Begin with one chain and one event type; do not claim multi-chain support until each chain has its own passing test suite and finality policy.
- Keep existing pollers, source tables, archive jobs and customer inputs untouched.
- Run read-only tests against public RPC endpoints only; no signing, broadcasting or wallet connection.
- Export a small review bundle with raw source references, normalized evidence and SHA-256 manifest.
- Require human review and explicit release approval before customer delivery.

## 12. Current project boundary

The current ProofFlow Auto-Pack is an internal candidate view with completeness/freshness checks and canonical payload hashes. It is not independently chain-verified. This specification defines the next release gate; it does not claim that the verifier has been implemented, tested or deployed.
