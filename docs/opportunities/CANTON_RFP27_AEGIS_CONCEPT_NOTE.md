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


## Competitive landscape checked on 2027-01-01

A public-signal review found multiple active or recently discussed concepts in the same RFP area. These are ecosystem proposals/discussions, not proof that any has been funded or accepted:

1. **LLORIX — Execution Evidence & Recovery Toolkit (forum post 2026-12-05; Dev Fund PR #1345).** Focus: correlating operation intent, submission attempts, ledger observations, interrupted execution recovery, and applicability. The post explicitly seeks a Champion and technical feedback. Source: https://forum.canton.network/t/rfp-27-canton-execution-evidence-recovery-toolkit-seeking-champion-and-technical-feedback/9619
2. **Koschei Sentinel — Canton Security Assurance Toolkit (listed in the grants-discuss topic feed).** The public summary describes a Canton evidence schema/adapter, privacy-aware assurance rules, evidence bundles, CLI/API, benchmark corpus, and reference integrations. Source: https://lists.sync.global/g/grants-discuss/topics
3. **Nurexen Labs / SafeGate — Independent Payment and Delivery Evidence Verification (forum post 2026-12-21).** Focus: privacy-preserving independent verification of payment settlement and delivery evidence for Canton payment-enabled applications. Source: https://forum.canton.network/t/rfp-27-independent-payment-and-delivery-evidence-verification/9681
4. **Adjacent RFP 20 activity — CantonGrid Invariants.** The SIG feed describes exact financial reconciliation checks for Canton applications. This creates overlap risk for a generic reconciliation product. Source: https://forum.canton.network/c/sigs/62

## Revised differentiation and stop/go decision

The original generic label "Privacy-Aware Evidence Workpapers" is not sufficiently differentiated. AEGIS should not submit that broad concept as-is.

A narrower hypothesis for validation is:

**AEGIS Evidence Integrity & Disclosure Conformance Kit** — a vendor-neutral, offline-first test harness that helps a Canton participant demonstrate that an exported evidence package is complete, internally consistent, reproducible, correctly redacted for a named recipient, and traceable to its authorized source. It would not re-implement payment settlement verification, transaction recovery, security monitoring, or Canton financial reconciliation. It would test evidence-package integrity and disclosure-policy conformance across approved source adapters.

Potential acceptance tests (all to be validated with Canton participants):
- detect missing, duplicated, reordered, stale, or hash-mismatched evidence records;
- preserve source provenance and distinguish observed data from operator assertions;
- verify that a redacted export contains only fields permitted by a declared disclosure profile;
- produce a deterministic manifest and machine-readable exceptions;
- run entirely on synthetic fixtures or participant-authorized exports, without assuming access to private Canton data.

**Critical caveat:** this is a differentiation hypothesis, not a confirmed unmet need. The public feed already shows adjacent work on evidence bundles and independent payment evidence. Before coding or submitting, AEGIS must obtain direct feedback from the Security SIG and at least one application/validator operator, and establish whether this narrow conformance-testing gap is real and not covered by existing proposals.

### Go / no-go gates

- **GO to discovery only:** request technical feedback and ask whether evidence-package integrity/redaction conformance is a distinct, reusable gap.
- **NO-GO to formal submission yet:** no confirmed Champion, no Canton integration, no authorized test data, no independent adopter, and no proof that the proposed gap is unaddressed.
- **NO-GO to buyer/revenue claims:** this is a possible ecosystem grant/public-good route, not a customer contract or earned revenue.
- Keep the existing ProofFlow commercial product separate. Any funded Canton component must be reusable public-good work with a clearly defined open-source license and must not imply that private AEGIS services are being funded.

## Updated decision

Proceed with a short, evidence-led discovery exchange only after explicit approval to contact the relevant public forum/SIG participants. Do not submit a proposal, publish a new PR, or promise a budget/timeline until the gap, Champion, eligibility, and deliverables are validated.
