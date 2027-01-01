# AEGIS Safe-to-RPC Evidence Bridge v0.1

**Status:** v0.2 bridge; collector pagination/counting hardening committed to the existing review branch only. Unit tests are authored but not executed; no live Safe API or RPC calls are claimed.

## Purpose
Conservatively normalize explicit ERC-20 transfer entries in a Safe Transaction Service snapshot and pair each with exactly one authorization row by transaction hash. The adapter supports the documented Safe v2 flat `ETHEREUM_TRANSACTION` transfer records as well as nested transfer arrays used by fixtures. The resulting claims can be passed to the existing two-endpoint rpc_dual_verifier.py.

## Flow
1. Fetch an executed-transaction snapshot with safe_tx_collector.py.
2. Load sanitized authorization JSON as a list of objects.
3. Collector follows bounded same-origin pagination and preserves raw rows; its distinct-record count uses Safe transfer IDs where available so multiple transfer rows sharing one transaction hash are not collapsed. The API's advertised `count` is treated as advisory because Safe documents a same-hash pagination/count caveat.\n4. Call normalize_safe_transfers(snapshot, authorizations).
5. Only a unique authorization match with matching token, recipient, raw amount, and optional sender becomes a dual-RPC claim.
6. Call verify_safe_snapshot(...) with two HTTPS RPC URLs and human-review the result.

## Exception handling
- NO_TRANSFER_DETAILS: Safe row does not include a transfers array.
- UNSUPPORTED_TRANSFER_TYPE: only explicit ERC-20 transfers are supported.
- ORPHAN_TRANSFER: no authorization row matches the transaction hash; not proof of wrongdoing.
- AMBIGUOUS_AUTHORIZATION: duplicate authorization matches.
- SAFE_AUTHORIZATION_MISMATCH: indexed transfer differs from authorization.
- AUTHORIZATION_INCOMPLETE / NOT_EVALUABLE: required evidence fields are missing or malformed.

## Safety and limitations
- Read-only only. No signing, wallet access, transaction submission, or state changes.
- Safe Transaction Service is an indexer, not an independent RPC receipt.
- Two RPC URLs are required by the existing verifier, but different URLs do not prove different operators.
- ERC-20 only; no native assets, NFTs, internal calls, bridge-specific settlement, or token decimal inference.
- A dual-provider event match does not prove DAO governance legitimacy, beneficiary identity, legal entitlement, or accounting treatment.
- No live data retrieval, test execution, production deployment, or audit opinion is claimed.
