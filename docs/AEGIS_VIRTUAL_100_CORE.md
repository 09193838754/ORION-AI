# AEGIS Virtual 100-Core Orchestrator v1

## What it is
A bounded orchestration/control plane for splitting a finite SHA-256d nonce
range into non-overlapping leases. It supports up to 100 virtual scheduling
slots. Active capacity is always capped by the count of real, available,
authorized workers supplied by the operator.

This is not a virtual CPU and does not manufacture compute. With one available
worker, the scheduler runs at capacity one even though it exposes 100 slots.
One hundred slots require one hundred real worker processes/cores (or an
equivalent authorized compute allocation) to provide 100-way parallel work.

## Scheduling model
1. Divide the nonce interval into finite chunks.
2. Lease each chunk to one idle worker; never issue overlapping ranges.
3. Accept results only for the worker's current lease.
4. Track completed ranges and hashes checked.
5. Stop issuing new work after a candidate is reported.
6. Reclaim a failed worker's lease only after the operator confirms that
   worker has stopped; otherwise duplicate work could occur.

The current implementation is a deterministic scheduler library. It does not
launch remote agents, implement a network protocol, fetch mining jobs, verify
pool shares, or submit shares.

## AI control plane
The AEGIS adaptive advisor in ai_optimizer.py can rank measured thread/chunk
configurations by throughput per watt while applying thermal and rejected-share
penalties. It is an optimizer, not a generative model and cannot improve
SHA-256d's underlying probability.

## Required next engineering stages
- Add durable lease state before distributed use.
- Add authenticated worker registration and heartbeat/lease expiry.
- Add a protocol adapter for a pool and independently verify job/target/share
  semantics before any share submission.
- Add explicit operator opt-in, per-host limits, thermal/power limits, and
  kill switch.
- Benchmark only on hardware and compute providers that explicitly authorize
  mining. GitHub Actions and hosted notebook runtimes are validation only.

## Economics gate
Do not start a deployment based on hashrate estimates alone. Require measured
hashrate, wall power, pool fees, accepted/rejected shares, network difficulty,
coin price, and electricity/hosting cost. Treat unverified revenue as zero.
