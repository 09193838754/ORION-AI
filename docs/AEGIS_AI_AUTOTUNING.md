# AEGIS AI hardware autotuning

The autotuner is a finite, operator-invoked benchmark for an authorized local
host. It tests a bounded matrix of real CPU thread counts and nonce chunk sizes,
then uses the adaptive advisor to rank the measured configurations.

## Run

Build the native worker using the existing CMake instructions, then run:

```bash
python -m aegis_miner.autotune --allow-local-cpu-benchmark \
  --binary ./build/aegis_sha256d_worker \
  --threads 1,2,4 --chunks 4096,16384 \
  --start 0 --stop 100000
```

For every configuration, provide total-system watts from a real power meter
and CPU temperature from a hardware monitoring tool. Do not guess these values.
The benchmark is limited to 10 million hashes per configuration, 24
configurations, and a 15-minute process timeout. It uses an all-zero target to
measure throughput over a fully exhausted finite range; it does not search for
a payable block or pool share.

## Interpretation and limitations

- The result is a short local SHA-256d throughput comparison, not a sustained
  mining benchmark and not a prediction of pool rewards.
- The advisor ranks measured hashes-per-watt while penalizing unsafe
  temperatures. It does not create compute or alter hardware settings.
- This module does not connect to Stratum, fetch jobs, submit shares, manage
  wallets, or claim revenue.
- Only benchmark hardware and infrastructure that you own or are explicitly
  authorized to use. Never run this workload on hosted CI/notebook services
  unless their terms expressly permit mining workloads.
- A real-mining integration remains a separate engineering gate: protocol
  correctness, job validation, share validation, worker authentication,
  durable job/lease state, and independent payout verification.
