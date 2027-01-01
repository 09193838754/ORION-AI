# AEGIS Control Tower v0.1 — local ProofFlow exception workbench

**Status:** source committed to the feature branch; not published, not connected to live systems, and not production-ready.

## Entry point
- `dashboard/index.html`

## Current snapshot represented
- Prospects listed: 3; qualified opportunities: 0.
- Paying customers: 0; signed contracts: 0; user-confirmed revenue: $0.
- Company OS tests authored: 12; execution not verified.
- PR #30: open draft, unmerged.

## Dashboard sections
- Overview: commercial status and immediate priorities.
- Sales: candidate prospects and evidence status.
- Product: ProofFlow and Settlement Truth Layer boundaries.
- Exception queue: import sanitized CSV/JSON locally, reconcile supplied rows, prioritize exceptions, and export a JSON workpaper.
- Risk: human approval gates and prohibited capabilities.

## Local import schema
Authorization CSV/JSON fields:
- `authorization_id,tx_hash,chain_id,token_address,recipient,amount_raw`

Receipt CSV/JSON fields:
- `tx_hash,chain_id,token_address,recipient,amount_raw,block_number,success`

The browser parses selected files locally. It does not transmit file contents, store them, or call any remote endpoint. Use public or synthetic records only; do not load confidential customer data.

## Exception semantics
- VERIFIED: supplied fields agree under the browser's deterministic rules. This is **not** live on-chain verification.
- PARTIAL: supplied fields disagree or receipt fields are invalid.
- AMBIGUOUS: duplicate authorization or receipt hash.
- UNKNOWN: no receipt row supplied; this is not evidence of non-payment.
- NOT_EVALUABLE: missing transaction hash.
- ORPHAN_RECEIPT: receipt hash has no matching authorization; this is not proof of unauthorized spending.

Triage scores are deterministic review priorities, not fraud probabilities.

## Safety and evidence limits
- No external APIs, RPC, explorer, Safe service, analytics, cookies, wallet connection, private-key handling, or transaction submission.
- No automatic email, quote, contract, invoice, or payment.
- No live monitoring or persistent browser storage.
- A matching supplied record is not proof of source authenticity, governance legitimacy, or canonical chain settlement.
- Update the manually maintained commercial snapshot only after checking source records.
- Never count a prospect as a customer, a proposed price as revenue, or an unconfirmed transfer as received funds.

## Validation still required
- Execute the Python unit test suite in a supported environment.
- Browser-test CSV and JSON imports with valid, malformed, duplicate, mismatch, missing, and orphan cases.
- Compare local triage results with the Python `intelligence.py` output.
- Do not market or publish the dashboard until tests, security review, privacy controls, and claims review are complete.

## Publishing
GitHub Pages is not configured and nothing has been deployed. Publishing is a separate owner-approved step. GitHub Pages sites can be publicly accessible, so remove private or sensitive material before publishing:
- https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
