# AEGIS Monero-style Stratum protocol parser

This stage adds a transport-independent parser for newline-delimited JSON-RPC
messages used by Monero-style pools. It is intentionally not a live network
client.

## Implemented
- Bounded UTF-8/JSON line parsing (64 KiB maximum).
- Strict parsing of login responses, job notifications, and submit responses.
- Validation of job id, blob hex/size, four-byte target, optional 32-byte
  RandomX seed hash, optional algorithm marker, and height.
- Explicit separation of pool target bytes from the native worker's target.
- A small in-memory job tracker: login required before notifications, changed jobs replace the active job, identical notifications are no-ops, and relogin resets the active session.

## Critical compatibility gate
Common Monero-style Stratum jobs send `target` as four bytes, e.g.
`b88d0600`. AEGIS now accepts this four-byte little-endian pool target in a
dedicated RandomX comparison mode, while preserving the 32-byte big-endian
mode for local synthetic benchmarks. These formats are NOT interchangeable. An audit of upstream XMRig `Job.cpp`
shows its 4-byte target is expanded to a 64-bit target using its own difficulty
formula; its RandomX result check compares the 64-bit word at hash offset 24
against that target (`JobResults.cpp`). AEGIS now mirrors the audited XMRig comparison for this pool-target mode:
expand the uint32 target as `UINT64_MAX / (UINT32_MAX / target32)`, then compare
the little-endian uint64 at digest byte offset 24. It does not convert the
pool target into a fabricated 256-bit threshold.

For explicit `rx/0` jobs only, AEGIS now uses the audited XMRig default nonce
offset of 39 bytes and requires a blob long enough to contain that four-byte
field. Other or missing algorithm markers fail closed. The parser also
requires the RandomX seed hash. These checks are a compatibility gate, not a
claim that every pool implementation or network fork is interchangeable.

## Job tracker semantics

The tracker applies notifications in arrival order and increments a local generation only when the active job changes. It does not claim to detect stale/out-of-order notifications because the parsed protocol messages provide no universal monotonic sequence number. It is an in-memory state helper only; it performs no scheduling or hashing.

## Not implemented
No TCP/TLS sockets, pool URL, wallet login, credentials, keepalive, job
scheduling, share creation, submit request, wallet, payout, or revenue. The
worker accepts a pool target only as a finite local-scan input; it does not
communicate with a pool. The submit-response helper only interprets a
provided response; it does not transmit anything.

## References
- XMRig proxy Stratum protocol examples: https://github.com/xmrig/xmrig-proxy/blob/master/doc/STRATUM.md
- XMRig Stratum extensions: https://github.com/xmrig/xmrig-proxy/blob/master/doc/STRATUM_EXT.md
- XMRig target parsing and nonce offset (`Job.cpp`): https://github.com/xmrig/xmrig/blob/master/src/base/net/stratum/Job.cpp
- XMRig RandomX hash target check (`JobResults.cpp`): https://github.com/xmrig/xmrig/blob/master/src/net/JobResults.cpp

A parser test passing is not proof of pool compatibility or accepted shares.
