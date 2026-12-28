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


## Intelligence decision layer (v1)
The report also produces an advisory decision for each valid candidate:
- `ELIGIBLE_FOR_HUMAN_REVIEW`: base estimate is positive, the deterministic downside scenario remains positive, and base net margin is at least 10%.
- `WATCH_ONLY`: the base estimate is positive but fails the downside robustness gate.
- `DO_NOT_MINE`: the base estimate is not positive or is hardware-incompatible.

The downside scenario applies a 10% coin-price decline, 10% network-hashrate increase, 5% power increase, 10% electricity-price increase, and a 1 percentage-point pool-fee increase. It also reports an estimated break-even electricity price.

This is a transparent rules-based decision layer, not machine learning and not an autonomous miner. It uses only operator-supplied values, labels confidence as low, and does not fetch live data. A human must verify current network metrics, price, pool payout rules, actual hardware hashrate and measured power before acting. DOGE merged-mining payout accounting remains outside this MVP.


## Quantum-inspired optimizer (v1)
CloudMine X now includes a QUBO-style one-hot candidate selector implemented with classical simulated annealing. It only considers candidates that passed the conservative stress gate and have positive stress-scenario net estimates. It returns one candidate for human review or `NO_SAFE_CANDIDATE`.

This is quantum-inspired mathematical optimization executed on an ordinary classical CPU. It does not use a quantum computer, is not a trained AI model, does not fetch live data, and does not start mining. The optimizer is a decision-support experiment; benchmark it against a simple deterministic ranking before relying on it.
