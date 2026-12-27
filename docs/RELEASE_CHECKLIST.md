# AEGIS ProofFlow — Release Checklist

This checklist distinguishes code readiness from production readiness. A checked item must have evidence in the repository or deployment environment.

## Included in this branch
- [x] Deterministic authorization-to-receipt comparison.
- [x] CSV/JSON input loader with required-field validation.
- [x] Explainable exception triage and orphan receipt review.
- [x] Customer-facing JSON and Markdown package generator.
- [x] SHA-256 checksums for generated report files.
- [x] Synthetic demo inputs and unit tests.
- [x] GitHub Actions workflow definition for Python 3.12 tests.

## Must be verified before calling it production-ready
- [ ] GitHub Actions run completes successfully on this branch.
- [ ] A reviewer runs the demo against the published synthetic examples and checks the output.
- [ ] Independent code/security review is completed.
- [ ] Secure customer intake, access control, retention, and deletion process is implemented.
- [ ] Live-chain evidence source is implemented and independently tested if on-chain verification is to be advertised.
- [ ] Hosting, monitoring, backups, incident response, and service-level commitments are implemented before offering a hosted service.
- [ ] Customer-facing legal, privacy, and commercial terms are reviewed.

## Safe first commercial scope
A human-reviewed, offline pilot using sanitized customer exports for one reporting period and one network. No wallet credentials, private keys, signatures, or transaction permissions. Agree scope, delivery, fee, data handling, and payment terms in writing before accepting customer data.

## Release gate
Until the unchecked production controls are completed, describe AEGIS as an early-stage read-only MVP suitable for a supervised evaluation — not as a launched independent blockchain, live monitoring network, audit platform, or 24/7 service.
