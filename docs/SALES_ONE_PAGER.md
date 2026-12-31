# AEGIS ProofFlow — Sales One-Pager

## A clear evidence trail for DAO treasury review

AEGIS ProofFlow reconciles sanitized payment authorization exports against transaction receipt exports and creates a reviewer-ready evidence pack.

### The workflow problem
Payment approvals and settlement records often live in separate exports. Manual reconciliation can make duplicate references, amount differences, missing receipts and unexplained receipts harder to triage.

### What the pilot delivers
- Deterministic matching of transaction hash, chain ID, token contract, recipient and raw amount.
- Exception queue for mismatches, duplicates, missing receipts and orphan receipts.
- JSON reconciliation report and Markdown reviewer workpaper.
- SHA-256 fingerprints for source inputs and generated outputs.
- Optional EVM ERC-20 receipt verification only under a separately agreed and tested scope.

### Initial evaluation scope
- One organization and one reporting period.
- Arbitrum One (chain ID 42161).
- Up to 100 authorization rows and 100 receipt rows.
- Synthetic demonstration first; sanitized customer exports only after written agreement.
- Human-supervised delivery; no hosted SaaS or 24/7 SLA.

### Why it is low-friction
- Read-only; no wallet connection, custody, signing or transaction submission.
- Browser demo processes files locally in the user's browser.
- No need to share private keys, seed phrases, signer access or passwords.
- Explainable comparison outcomes and reproducible fingerprints.

### Boundaries
AEGIS is an evidence workpaper, not an audit, fraud verdict, legal/accounting opinion, proof of governance legitimacy, or guarantee that all errors will be found. A MATCH only means the supplied fields agree. A missing receipt is not proof of non-payment. Human review remains mandatory.

### Commercial model
Fixed-scope paid pilot. Fee, delivery window, data handling, retention, acceptance criteria and USDC network are quoted and agreed in writing after a fit check. No public price or wallet address is embedded in the demo.

### Next step
Request a synthetic-data walkthrough and 20-minute workflow fit check. A written quote follows only if the workflow fits the current product boundary.

Repository: https://github.com/09193838754/ORION-AI
