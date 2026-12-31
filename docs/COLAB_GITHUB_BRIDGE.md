# AEGIS GitHub and Google Colab bridge (v2)

## Purpose
The bridge runs checks in a temporary Colab runtime and publishes a timestamped JSON report to the feature branch. ChatGPT can then read the report from GitHub without access to the live Colab kernel.

## Run
Open the notebook notebooks/AEGIS_GitHub_Colab_Bridge.ipynb in Colab and run all cells from top to bottom. It checks Rust unit tests, Python unit tests, builds the PyO3 wheel with maturin, installs it, and runs binding smoke tests.

## One-time secret setup
In Colab's left-side Secrets panel, add a fine-grained GitHub token named GH_TOKEN. Restrict it to 09193838754/ORION-AI and grant Contents: Read and write only. Enable notebook access to that secret. Never paste the token into chat or a notebook cell. No Actions, administration, secrets-management, or deletion permission is needed.

## Report delivery
Successful upload creates a timestamped JSON report under reports/colab/ on feature/aegis-colab-bridge-v2. The runner retries transient upload errors up to three times, prints the HTTP status and path, saves a local copy regardless, and returns a non-zero process status if any validation step fails. If the token is absent or upload fails, the local JSON report remains available in the Colab file browser.

## Security and scope
No wallet credentials, private keys, signing, transaction submission, custody, asset movement, production deployment, outreach, or merge. This is report-based synchronization, not direct access to Colab's live memory or terminal. Colab is not guaranteed to run 24/7.
