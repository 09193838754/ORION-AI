# Canton Development Fund RFP 27 — AEGIS concept note

**Prepared:** 2027-01-01  
**Status:** Internal discussion draft only; not submitted  
**Target:** Canton Development Fund RFP 27 — Security Monitoring, Auditability and Evidence  
**Potential route:** External proposal with a Tech & Ops Committee Champion; proposal may be opened as `Needs Champion` according to the Foundation's published guide.

## Opportunity assessment

The Canton Foundation's current Development Fund roadmap explicitly includes RFP 27 for reusable security logging, monitoring, alerting, audit trails, compliance evidence, and security metrics while preserving Canton's privacy model.

This is a closer match to AEGIS's evidence provenance, exception workpapers, reproducible hashes, and review trail than the Filecoin R&D RFPs found in this scan. It is **not yet a confirmed customer opportunity**. It is a potential ecosystem-funded public-good proposal and a route to meet technical stakeholders.

## Proposed public-good work package

**Working title:** Privacy-Aware Evidence Workpapers for Canton Ecosystem Operations

Build and publish a small, reusable, open-source reference tool that:
1. Ingests only explicitly authorized operational evidence (initially operator-exported records or approved APIs; no assumptions about public access to private Canton data).
2. Produces versioned, provenance-preserving evidence records and exception workpapers.
3. Supports SHA-256 content fingerprints and reproducible report manifests.
4. Separates observed facts, operator assertions, and analyst interpretations.
5. Provides role-scoped export and redaction controls suitable for selective disclosure.
6. Documents threat model, data boundaries, retention, and privacy assumptions.

## Critical fit conditions

- Canton RFP 27 requires a clear threat model, scope (entity or network level), source data requirements, and privacy/access-control/selective-disclosure design.
- AEGIS currently has no verified Canton integration. The initial work must be a prototype using synthetic fixtures or data explicitly supplied by an authorized participant.
- The grant is for public-good ecosystem work, not a subsidy for a private-only product. Any proposed deliverables must be reusable by multiple Canton participants and published under an acceptable open-source license.
- AEGIS is not an auditor and must not claim certification, fraud detection, or independent verification without the relevant evidence and review.

## Milestones for discussion (not a funding request)

1. **Discovery and threat model:** confirm operator workflows, data classes, privacy boundaries, and acceptance criteria with a Canton SIG/Champion.
2. **Reference prototype:** schema, fixture adapter, evidence ledger, redaction model, and reproducible workpaper output.
3. **Validation:** test with authorized sample data, privacy review, failure/replay tests, and documented limitations.
4. **Public release:** open-source code, operator guide, test corpus, and maintenance plan.

No budget, duration, delivery date, or funding amount is proposed until Canton confirms scope and eligibility.

## Questions for the Foundation

1. Is RFP 27 still accepting external proposals in January 2027?
2. Would a privacy-aware evidence-workpaper reference tool fit the RFP, or is a different roadmap area more appropriate?
3. What SIG and Champion should review the concept before a formal proposal?
4. Are there existing tools or initiatives this work must extend rather than duplicate?

## Sources

- Canton Development Fund onboarding and proposal guide: https://guide.canton.foundation/
- 2026–2028 Strategic Roadmap and RFPs: https://github.com/canton-foundation/canton-dev-fund/blob/main/2026-2028-strategic-roadmap.md
- RFP 27: Security Monitoring, Auditability and Evidence (within the roadmap above)

## Decision

**Proceed only to a scoping conversation.** Do not submit a grant proposal, claim funding eligibility, or treat Canton Foundation as a buyer until the Foundation confirms fit and a Champion path.
