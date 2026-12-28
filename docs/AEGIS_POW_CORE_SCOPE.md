# AEGIS Proof-of-Work Core — Scope and Safety

## What is implemented

- A transparent, local SHA-256d nonce-search reference kernel.
- Input validation for the 76-byte header prefix, target, and nonce range.
- Deterministic unit tests and a Google Colab validation notebook.

## What is not implemented

- No Stratum or other pool connection.
- No live block-template/job acquisition.
- No share submission, wallet handling, payout, or autonomous execution.
- No cloud-runtime concealment, disguised workload, or policy circumvention.

## Runtime boundary

The Colab notebook is a compile/test harness only. Do not use GitHub-hosted runners or Colab as disguised mining workers. Real mining requires a compatible algorithm, valid work from a pool or node, and compute hardware or a compute provider that explicitly permits mining. SHA-256d CPU scanning is a reference implementation and is not economically competitive with Bitcoin ASIC mining.

## Next engineering step

Select a coin and its supported pool protocol, then implement a separately reviewed adapter for authorized worker environments. Keep all execution disabled by default and require explicit operator configuration.
