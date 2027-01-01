# AEGIS Safe Evidence Collector v0.1

**Status:** source committed to the review branch only. Not executed against the live Safe API in this change; not production-ready.

## Purpose
Fetch public, indexed, executed Safe transactions on Arbitrum One using the official Safe Transaction Service API. The collector is a bounded, read-only GET client. It preserves raw provider records and provenance in a JSON snapshot.

## Official endpoint
- Base: `https://api.safe.global/tx-service/arb1`
- Route: `GET /api/v2/safes/{address}/all-transactions/`
- Network: Arbitrum One, chain ID 42161.
- Pagination: `limit` and `offset` via the service's `next` URL.
- The API documentation says this endpoint returns executed Safe transactions and notes a pagination count caveat when multiple records share a transaction hash.

Official documentation:
- https://docs.safe.global/core-api/transaction-service-reference/arbitrum
- https://docs.safe.global/core-api/transaction-service-overview

## Run
```bash
python safe_tx_collector.py --safe 0xYOUR_ARBITRUM_SAFE --out safe-snapshot.json --limit 100 --max-pages 5
```

The collector:
- permits only the official HTTPS `api.safe.global` Arbitrum One endpoint;
- validates the Safe address;
- uses GET only;
- bounds pages to 1–10 and page size to 1–100;
- rejects pagination links that leave the approved host/path;
- preserves provider records, page metadata, timestamps, and limitations;
- does not submit transactions, access wallets, or handle keys.

## Important boundaries
- The Safe Transaction Service is an indexer/API, not an independent RPC verifier.
- This endpoint is for executed transactions; it does not fetch pending proposal queue items.
- The output is raw source evidence. It is not automatically converted to authorization rows or treated as proof of DAO approval.
- The service documents a pagination count caveat for repeated transaction hashes; do not rely solely on its count field.
- No live API call or unit test execution is claimed by this commit.
- Next validation: run the collector against a known public Arbitrum Safe, inspect returned record variants, then reconcile transaction hashes against a separately configured read-only RPC using `rpc_dual_verifier.py`. Do not silently downgrade dual-provider checks to one provider.
