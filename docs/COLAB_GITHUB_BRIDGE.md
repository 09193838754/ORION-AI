# AEGIS GitHub ↔ Google Colab bridge

## What it does
1. Colab clones the public repository at `feature/aegis-colab-bridge-v1`.
2. Installs Rust in the temporary Colab runtime.
3. Runs `cargo test` for `rust_core`.
4. Runs the Python unittest suite.
5. Builds the PyO3 extension with maturin and runs a Python import/smoke test when build succeeds.
6. If a GitHub token is supplied through Colab Secrets as `GH_TOKEN`, uploads a timestamped JSON report to `reports/colab/` on `feature/aegis-colab-bridge-v1`.

## Start
Open `notebooks/AEGIS_GitHub_Colab_Bridge.ipynb` in Google Colab and run cells from top to bottom. Colab is a temporary interactive runtime, not a guaranteed 24/7 service.

## GitHub token
Create a fine-grained personal access token restricted to repository `09193838754/ORION-AI` with **Contents: Read and write** only. Add it in Colab's Secrets panel under the exact name `GH_TOKEN`, and enable notebook access to that secret. Never paste the token into notebook cells or chat. The token is used only to create a report file on the named feature branch; it is not used for workflows, deployments, releases, or production changes. You may omit the token to run tests and download the report manually.

## Report interpretation
Each test step has its own exit code and output tail. A failed step remains visible in the report; no result is silently treated as a pass. The report identifies the tested commit. It contains no wallet credentials or private keys.

## Boundaries
- Read-only with respect to blockchain networks.
- No wallet connection, signing, transaction submission, custody, or asset movement.
- Does not merge PRs, deploy, publish releases, send outreach, or alter production.
- Rust is not considered integrated or production-ready until Colab reports a successful compile, unit tests, Python extension build, and smoke test, followed by code review.
- A successful comparator test validates only supplied field comparison; it is not on-chain verification, audit, finality, or proof of authorization.
