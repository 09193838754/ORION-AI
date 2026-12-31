# AEGIS ProofFlow Browser Demo

This is a static, browser-local demonstration of the AEGIS ProofFlow reconciliation workflow.

## Run
Open index.html in a modern browser, choose "Load synthetic demo data", then "Run reconciliation". For uploaded data, choose one authorization CSV/JSON and one receipt CSV/JSON.

## Privacy boundary
- Files are read in the current browser tab and processed in memory.
- The page has no upload endpoint, external JavaScript, analytics, wallet connector, RPC request, or network API call.
- SHA-256 fingerprints use the browser Web Crypto API. Use a modern browser in a secure context (for example HTTPS) for checksum generation.
- The public demo is for synthetic data only. Do not upload client-confidential or personal data.

## Input schemas
Authorization CSV columns: authorization_id, tx_hash, chain_id, token_address, recipient, amount_raw
Receipt CSV columns: tx_hash, chain_id, token_address, recipient, amount_raw, block_number, success

Amounts must be positive canonical unsigned integers in raw token units. Token and recipient must be 20-byte EVM hex addresses. Transaction hashes must be 32-byte hex strings. The initial commercial scope is Arbitrum One (42161).

## Outputs
JSON result report, Markdown reviewer workpaper, and SHA-256 input fingerprints.

## Important limitations
This demo compares supplied files only. It does not verify blockchain state, governance authorization, recipient identity, or legal entitlement. A MATCH is not payment approval. Exceptions are review items, not fraud findings. This is not an audit, assurance opinion, hosted service, or 24/7 monitor.

For commercial scope, see docs/COMMERCIAL_PILOT.md and docs/PRODUCT_BRIEF.md.
