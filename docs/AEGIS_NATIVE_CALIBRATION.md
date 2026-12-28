# AEGIS Native Calibration

This calibration layer measures the existing native SHA-256d kernel on the
machine that runs it. It compares a small set of **real** worker-thread and
chunk-size configurations, then recommends the fastest measured configuration
for that finite test.

## Run

After building the native worker:

```bash
cmake -S aegis_miner/native -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel 2
python -m aegis_miner.benchmark --binary ./build/aegis_sha256d_worker \
  --nonce-count 250000 --threads 1,2,4 --chunks 4096,65536 \
  --allow-local-cpu-scan
```

The runner refuses to start without explicit acknowledgement. Thread counts are
capped at the host's reported logical CPU count and at eight; the 100 virtual
scheduler slots are not treated as physical cores. The default benchmark uses
a finite nonce interval and a zero target so it measures the full interval
rather than stopping at an easy hit.

## What the result means

The JSON contains every measured trial, the observed hashes/second, and the
best configuration from this short run. Repeat on the intended hardware before
using the recommendation. This is not a sustained thermal/power test.

No pool protocol, job subscription, share validation/submission, wallet,
payout, or revenue accounting is implemented here. A fast finite benchmark
does not establish that a network block or pool share will be found. Profit
must be evaluated separately using measured wall power, electricity price,
pool fees, network difficulty, and independently verified payouts.
