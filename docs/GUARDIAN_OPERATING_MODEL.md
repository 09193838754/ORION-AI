# AEGIS Guardian — operating model

## Purpose
Guardian is the safe supervisory layer for AEGIS. Each scheduled CI run compiles the
code, executes unit tests, runs OmniScan against public GitHub issue search, and
writes `reports/guardian-health.json` plus the opportunity report.

## What it can do
- Detect syntax and regression failures.
- Run the deterministic ProofFlow test suite.
- Refresh the bounded public GitHub bounty/grant lead list.
- Record timestamps, step output tails, scanner errors, and a SHA-256 digest.
- Mark the run HEALTHY, DEGRADED, or FAIL.

## Recovery and self-modification boundary
The first release is intentionally not allowed to rewrite source code, merge branches,
change permissions, deploy, contact prospects, or touch wallets. A failing run is
made visible as a failed Actions run and a diagnostic artifact is retained. This is
safer than allowing an unverified model to patch production code. A future repair
agent may propose a patch on a separate branch, but it must pass the full test suite
and receive human review before merge.

## Hourly operation limitation
The workflow includes an hourly schedule. GitHub scheduled workflows execute only
from the repository's default branch. Since this implementation currently lives on
`feature/proofflow-evidence-mvp`, hourly execution does not become active until
the pull request is reviewed and merged into the default branch. A manual or push
run on the feature branch can still validate the implementation.

## AI boundary
The current Guardian is an explainable automation supervisor, not a hosted LLM.
No model API, paid inference, or secret is configured. It does not claim autonomous
reasoning or perfect repair. Model-assisted diagnosis can be added later behind
strict permissions, isolated branches, tests, and human approval.
