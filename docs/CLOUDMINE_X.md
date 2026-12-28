# AEGIS CloudMine X — MVP

## Scope
CloudMine X is a read-only mining economics engine, not a miner. It compares operator-supplied hashrate, network hashrate, reward, price, power, electricity and pool-fee assumptions.

| Coin | Algorithm | Expected hardware |
|---|---|---|
| ZEC | Equihash 200,9 | ASIC |
| XMR | RandomX | CPU |
| RVN | KawPoW | GPU |
| LTC | Scrypt | ASIC |
| DOGE | Scrypt, typically merged-mined with LTC | ASIC |

Profiles must be checked against current protocol and pool data before any operation.

## Architecture
1. Coin/algorithm registry.
2. Input validator rejects missing, non-finite, negative or inconsistent inputs.
3. Economics engine estimates expected coins/day from the local/network hashrate share and daily blocks; subtracts pool fee and electricity.
4. Ranker sorts estimates and highlights positive estimates.
5. JSON report includes assumptions, errors and limitations.

Formula:
expected_coins_per_day = (local_hashrate / network_hashrate) * blocks_per_day * block_reward

net_usd_per_day = expected_coins_per_day * coin_price * (1 - pool_fee_pct / 100) - (power_w * 24 / 1000 * electricity_usd_kwh)

All hashrates must use the same unit (H/s). This simplified estimator does not model stale shares, pool luck, orphan blocks, halvings, merged-mining payout rules, taxes, hardware depreciation, cooling or changing difficulty.

## Free-tier boundary
- GitHub repository storage and GitHub Actions are not a free, persistent mining farm.
- Free Google Colab is temporary interactive compute, not a supported always-on mining host. Do not bypass provider acceptable-use restrictions or run persistent miners there.
- This repository does not install mining binaries, connect to pools, start proof-of-work loops, rent compute, access wallets or create payouts.
- Real mining requires hardware or explicitly authorized compute and a lawful pool/account.

## Run
python cloudmine.py --input examples/cloudmine_candidates.example.json --out cloudmine-report.json

Example values are illustrative, not live network data. A positive estimate is not proof of achievable revenue.
