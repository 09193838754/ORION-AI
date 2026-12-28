# AEGIS RandomX CPU backend (optional)

This adds an optional native RandomX proof-of-work scanner, a CPU-oriented
algorithm used by Monero. It is not a pool miner yet. The worker accepts a
caller-supplied block blob, RandomX seed key, nonce offset, target, and finite
nonce range. It hashes the supplied blob with the nonce field changed in
little-endian order and compares the digest against the supplied target.

## Build

The existing SHA-256d worker remains independent. RandomX is enabled only if
the host has the RandomX development header and library discoverable by CMake:

```bash
cmake -S aegis_miner/native -B build
cmake --build build --config Release
```

The optional executable is `build/aegis_randomx_worker`. It uses RandomX
light mode (cache, no multi-gigabyte dataset) and therefore needs substantial
RAM; the library itself initializes a large cache. If memory is insufficient,
the worker exits rather than silently switching algorithms.

## Invocation

```text
aegis_randomx_worker <blob_hex> <seed_key_hex> <nonce_offset> <target256_be_hex> <start_nonce> <stop_nonce_exclusive> <threads> [chunk_size]
```

The blob and seed must come from a valid, current network job; this prototype
does not fetch or validate jobs. The nonce offset must match the network's
block-template serialization. The target must be independently decoded from
the current network difficulty. Incorrect job, seed, nonce, or target data
makes results invalid.

## Boundaries

- Finite local scan only; no Stratum/Monero pool connection, job refresh,
  share validation/submission, wallet, payout, or revenue accounting.
- Use only authorized hardware. This worker is not intended for hosted CI.
- RandomX's memory and CPU demands may make low-memory phones unsuitable.
- A successful local hash is not proof of an accepted pool share or block.
