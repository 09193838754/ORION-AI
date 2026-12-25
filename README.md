# AEGIS OmniScan — Blockchain Opportunity Radar

AEGIS OmniScan is a research-only opportunity discovery MVP. It searches public GitHub issues for blockchain/Web3 bounty, reward and grant work, ranks leads using transparent evidence rules, and exports a timestamped JSON + Markdown report.

## What it does
- Searches public GitHub issue data across eight query families: blockchain/Web3 bounties, grants, bug bounties, smart-contract audit contests, retroactive grants, hackathon prizes and ecosystem grants.
- Deduplicates by issue URL and filters out closed items.
- Extracts stated reward amounts when explicitly present; it never invents a payout.
- Scores evidence quality and freshness, not probability of profit.
- Produces a report artifact for manual review.

## What it does NOT do
- It does not trade, connect to wallets, sign transactions, move funds, or guarantee income.
- A GitHub issue is a lead, not proof that a bounty is funded or payable. Verify sponsor, terms, eligibility, deadline, acceptance criteria and payment method on the original project page before spending time or money.
- This MVP does not scan every chain or every airdrop/DeFi protocol. Initial coverage is public GitHub bounty/grant work only.

## Automated runs
The workflow is configured for a six-hour schedule and manual dispatch, but the linked GitHub account currently displays an account-level Actions-disabled message. Therefore automated runs are NOT confirmed and should be treated as unavailable until GitHub restores Actions. This is not a 24/7 service.

## Run from Android using Google Colab
1. Open the notebook: https://github.com/09193838754/ORION-AI/blob/main/notebooks/AEGIS_OmniScan_Manual_Run.ipynb
2. Choose **Open in Colab** (or open the notebook in Colab using its GitHub URL).
3. Run the cells in order. The notebook downloads the public scanner source, executes it, and offers the JSON and Markdown reports for download.
4. This is a manual scan, not background or scheduled monitoring.

## Run locally
```bash
python scanner.py --out reports
```

The scanner uses only Python's standard library. Set `GITHUB_TOKEN` to increase API rate limits. Never commit tokens or wallet secrets.

## Reports
Each run creates:
- `opportunities.json` — machine-readable leads with source URLs and evidence notes.
- `report.md` — human-readable Persian summary.

## Commercial direction
The first potential paid product is a verified opportunity research brief for Web3 teams and independent builders. Customer leads and sales are not yet integrated; no customer or revenue is claimed by this repository.
