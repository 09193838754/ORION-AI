# AEGIS RandomX Profitability Gate

The XMRig launcher now requires a profitability preflight before starting. The estimate uses operator-supplied measurements and refreshed market/network values; it does not fetch live data, mine, connect to a pool, or verify payments.

## Formula
- Expected XMR/day = block reward × 86,400 × (measured hashrate / network difficulty) × uptime.
- Gross USD/day = expected XMR/day × XMR/USD price.
- Pool fee = gross revenue × pool fee percentage.
- Electricity = measured whole-device wall watts / 1000 × 24 × USD/kWh × uptime.
- Net/day = gross − pool fee − electricity − other daily costs.

Network difficulty already reflects the 120-second target block interval; do not multiply by 720 again. Break-even electricity cost uses the same uptime factor as revenue and electricity consumption.

## Launch gate
The launcher refuses to start unless all required profitability inputs are supplied and estimated net profit is strictly greater than the minimum threshold (default $0.05/day). Use a benchmark from this exact device and a wall-power meter. Refresh price, difficulty and reward immediately before launch. The gate cannot independently detect stale or falsified manual inputs.

```bash
python -m aegis_miner.xmrig_launcher --pool stratum+ssl://POOL_HOST:PORT --wallet YOUR_PUBLIC_XMR_ADDRESS --threads 2 --hashrate-hs MEASURED_HS --power-watts MEASURED_WATTS --electricity-usd-kwh YOUR_RATE --xmr-price-usd CURRENT_PRICE --network-difficulty CURRENT_DIFFICULTY --minimum-profit-usd-day 0.05
```

## Boundaries
- Virtual CPU slots do not create physical hashpower.
- XMRig `--cpu-max-threads-hint` is a tuning hint, not a hard CPU cap.
- Never mine on a cloud host unless its terms explicitly permit it and the account owner authorizes it.
- Do not use CI runners, free notebooks or promotional credits for mining.
- Count revenue only after pool-accepted shares and a verifiable pool/on-chain payout.
- XMRig still owns Stratum, job updates, share submission and accepted/rejected accounting; AEGIS does not independently verify pool payouts.

Tests: `python -m unittest tests.test_profitability tests.test_xmrig_launcher`
