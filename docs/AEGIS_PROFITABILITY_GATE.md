# AEGIS RandomX Profitability Gate

## Purpose

This module estimates expected Monero (XMR) mining revenue and operating cost before an operator decides whether to run XMRig. It does not mine, connect to a pool, fetch live data, or verify payments.

## Formula

- Expected XMR/day = block reward × 86,400 seconds/day × (measured hashrate / network difficulty) × uptime. Network difficulty is hashes per block, so the 120-second target block interval is already reflected in difficulty; do not multiply by 720 again.
- Gross USD/day = expected XMR/day × XMR/USD price.
- Pool fee = gross revenue × pool fee percentage.
- Electricity = measured wall watts / 1000 × 24 × USD/kWh × uptime.
- Net/day = gross − pool fee − electricity − other daily costs.

Use network difficulty (not network hashrate) in the formula. Inputs must be current and independently checked. Use wall-power measurement, not CPU TDP or a guess.

## Run

```bash
python -m aegis_miner.profitability \
  --hashrate-hs 10000 \
  --power-watts 100 \
  --electricity-usd-kwh 0.10 \
  --xmr-price-usd 400 \
  --network-difficulty 800000000000 \
  --block-reward-xmr 0.6 \
  --pool-fee-percent 1 \
  --minimum-profit-usd-day 0.05
```

Exit code 0 means the estimate exceeds the configured minimum daily profit. Exit code 2 means it does not. This is a preflight estimate only and does not automatically stop or start XMRig.

## Important boundaries

- A virtual CPU slot is not a physical core and creates no hashpower.
- XMRig `--cpu-max-threads-hint` is an auto-configuration hint, not a hard CPU cap.
- Never mine on a cloud host unless its terms explicitly permit it and the account owner authorizes it.
- Do not use CI runners, free notebooks, or promotional credits for mining.
- Count revenue only after pool-accepted shares and a verifiable pool/on-chain payout.
- Profitability can change with price, difficulty, stale inputs, pool luck, rejected shares, downtime, payout thresholds, and hardware wear.
- The module is not integrated as an automatic launch interlock yet; operator review is required before mining.

## Validation

Tests: `python -m unittest tests.test_profitability`.
