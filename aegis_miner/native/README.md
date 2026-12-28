# AEGIS Native Parallel SHA-256d Engine (prototype)

This is a native C++17 CPU worker kernel for **finite, operator-supplied nonce ranges**.
It uses OpenSSL SHA-256, independent worker threads, atomic chunk allocation, and reports
measured hashes/second for the exact run.

## Build (Linux)

```bash
sudo apt-get install -y build-essential cmake libssl-dev
cmake -S aegis_miner/native -B build
cmake --build build --config Release -j
```

## Run

Arguments:
1. 76-byte header prefix as 152 hex characters
2. target as 64 hex characters in conventional big-endian numeric form
3. start nonce (inclusive)
4. stop nonce (exclusive; at most 4294967296)
5. worker thread count
6. optional chunk size (default 4096)

```bash
./build/aegis_sha256d_worker <header76_hex> <target256_be_hex> 0 1000000 4 4096
```

Use a target and header obtained from a source where you are authorized to perform the work.
The scanner stops at the supplied finite range or after finding a valid nonce. It reports
measured throughput, not expected income.

## Important boundaries

- This prototype has no Stratum/pool adapter, no job acquisition, no share submission,
  no wallet, no payout, and no background service.
- It does not conceal mining or bypass cloud-provider rules.
- SHA-256d CPU scanning is not economically competitive with Bitcoin ASIC mining.
- More threads do not guarantee more speed; memory, CPU scheduling, thermal limits,
  OpenSSL build options, and power cost matter.
- Run only on hardware and compute services whose owner and provider explicitly permit mining.
