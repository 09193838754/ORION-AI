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
Common Monero-style Stratum examples send `target` as four bytes, e.g.
`b88d0600`. The current AEGIS native RandomX scanner accepts a 32-byte
big-endian target. These formats are NOT interchangeable. An audit of upstream XMRig `Job.cpp`
shows its 4-byte target is expanded to a 64-bit target using its own difficulty
formula; its RandomX result check compares the 64-bit word at hash offset 24
against that target (`JobResults.cpp`). AEGIS currently compares a full
256-bit byte sequence. Merely padding or reversing the pool target would
therefore be incorrect. This parser retains the original little-endian pool
target and deliberately returns no converted 256-bit target.

Likewise, nonce offset is not guessed: upstream XMRig currently derives it
from the selected algorithm family (39 bytes for its default branch, with
algorithm-specific exceptions), rather than from a universal Stratum constant.
AEGIS does not yet carry enough validated algorithm/version metadata to adopt
that rule safely. A job is therefore marked NOT compatible for native scanning
until target conversion and the nonce field are independently implemented and
verified against authoritative test vectors.

## Job tracker semantics

The tracker applies notifications in arrival order and increments a local generation only when the active job changes. It does not claim to detect stale/out-of-order notifications because the parsed protocol messages provide no universal monotonic sequence number. It is an in-memory state helper only; it performs no scheduling or hashing.

## Not implemented
No TCP/TLS sockets, pool URL, wallet login, credentials, keepalive, job
scheduling, nonce mutation, target conversion, share creation, submit request,
wallet, payout, or revenue. The submit-response helper only interprets a
provided response; it does not transmit anything.

## References
- XMRig proxy Stratum protocol examples: https://github.com/xmrig/xmrig-proxy/blob/master/doc/STRATUM.md
- XMRig Stratum extensions: https://github.com/xmrig/xmrig-proxy/blob/master/doc/STRATUM_EXT.md
- XMRig target parsing and nonce offset (`Job.cpp`): https://github.com/xmrig/xmrig/blob/master/src/base/net/stratum/Job.cpp
- XMRig RandomX hash target check (`JobResults.cpp`): https://github.com/xmrig/xmrig/blob/master/src/net/JobResults.cpp

A parser test passing is not proof of pool compatibility or accepted shares.
