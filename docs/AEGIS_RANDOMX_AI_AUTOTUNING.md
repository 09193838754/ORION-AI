# AEGIS RandomX AI Autotuning

The `aegis_miner.randomx_autotune` module connects the existing adaptive
worker advisor to the optional native RandomX CPU worker.

## What it does
- Runs bounded RandomX throughput trials over an explicit nonce interval.
- Caps each trial at 10,000,000 hashes and each candidate matrix at 24 configs.
- Uses a synthetic blob/seed and an all-zero target, so the trial measures
  throughput only; it is not a valid pool job and cannot produce a payable share.
- Records operator-measured wall power and CPU temperature and ranks the
  thread/chunk configurations with the existing advisory learner.
- Stops the candidate sweep when the advisor recommends a thermal safety stop.

## Invocation from Python

```python
from pathlib import Path
from aegis_miner.randomx_autotune import run_randomx_autotune

report = run_randomx_autotune(
    Path("./build/aegis_randomx_worker"),
    [1, 2], [64, 256],
    blob_hex="00" * 76,
    seed_key_hex="11" * 32,
    nonce_offset=39,
    start=0, stop=100_000,
    measurement_reader=lambda config: (42.0, 62.0),  # replace with real meter/sensor readings
)
print(report)
```

Replace the measurement callback with actual readings from a wall power meter
and a hardware temperature sensor. Do not enter estimates as measurements.

## Important limits
This is a finite local benchmark, not continuous mining. It does not fetch or
validate current RandomX network jobs, connect to a pool, submit shares, manage
a wallet, or record payouts. The synthetic input and zero target are deliberate.
A successful benchmark or AI ranking does not establish mining profitability.
RandomX memory requirements may exceed low-memory phones. GitHub-hosted CI is
for code validation only, not for mining.
