# AEGIS OmniScan — Blockchain Opportunity Radar

AEGIS OmniScan is a research-only opportunity discovery MVP. It searches public GitHub issues for blockchain/Web3 bounty, reward and grant work, ranks leads using transparent evidence rules, and exports a timestamped JSON + Markdown report.

## What it does
- Searches public GitHub issue data for open Web3/blockchain bounty and grant leads.
- Deduplicates by issue URL and filters out closed items.
- Extracts stated reward amounts when explicitly present; it never invents a payout.
- Scores evidence quality and freshness, not probability of profit.
- Produces a report artifact for manual review.

## What it does NOT do
- It does not trade, connect to wallets, sign transactions, move funds, or guarantee income.
- A GitHub issue is a lead, not proof that a bounty is funded or payable. Verify sponsor, terms, eligibility, deadline, acceptance criteria and payment method on the original project page before spending time or money.
- This MVP does not scan every chain or every airdrop/DeFi protocol. Initial coverage is public GitHub bounty/grant work only.

## Automated runs
GitHub Actions runs every 6 hours and can also be started manually. Scheduled runs can be delayed by GitHub; this is periodic cloud execution, not a continuously running 24/7 server.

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
