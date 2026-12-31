# AEGIS Control Tower v0 — static operations dashboard

**Status:** source added to the feature branch; not published, not connected to live systems, and not production-ready.

## Purpose
Provide a phone-friendly, Persian, read-only management view for the AEGIS Company OS workstream. The dashboard is a manually maintained snapshot, not a live CRM or telemetry service.

## Entry point
- `dashboard/index.html`

## Current snapshot represented
- Prospects listed: 3.
- Qualified opportunities: 0.
- Paying customers: 0.
- Signed contracts: 0.
- User-confirmed received revenue: $0.
- Company OS tests authored: 12; execution not yet verified.
- PR #30: open draft, unmerged.

## Sections
- Overview: commercial truth and immediate priorities.
- Sales: the three prospect records and their evidence status.
- Product: ProofFlow and Company OS implementation boundaries.
- Risk: human approval gates and prohibited capabilities.

## Safety and data integrity
- No external APIs, analytics, cookies, wallet connection, private-key handling, or transaction submission.
- No automatic email, quote, contract, invoice, or payment.
- Do not represent the static snapshot as current live data.
- Update the snapshot only after verifying the relevant source records.
- Never count a prospect as a customer, a proposed price as revenue, or an unconfirmed transfer as received funds.
- Do not publish this page as a customer-facing product page until the claims and public data have been reviewed.

## Publishing
GitHub Pages can host static HTML from a repository branch, but this change does **not** configure Pages or deploy anything. Publishing is a separate owner-approved step. GitHub documents that Pages sites are publicly accessible, so remove private or sensitive material before publishing:
- https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
