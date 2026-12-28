# AEGIS local native cluster runner

The `aegis_miner.cluster_runner` module connects the lease coordinator to the
native finite-range SHA-256d executable. Each active slot is one local native
process, and each process uses one native thread. The requested worker count
is capped at both 100 and the host's reported logical CPU count.

Example after building the native executable:

```bash
python -m aegis_miner.cluster_runner \
  --header <152-hex-character-header-prefix> \
  --target <64-hex-character-big-endian-target> \
  --start 0 --stop 1000000 --workers 4 --chunk-size 100000 \
  --allow-local-cpu-scan
```

The explicit `--allow-local-cpu-scan` flag prevents accidental invocation.
Only use hardware and providers whose owner and terms explicitly permit this
work. This is still not a pool client: no network jobs, accepted shares,
wallet, payout, or background service are implemented. The workflow tests
this runner using a finite deterministic smoke case only.
