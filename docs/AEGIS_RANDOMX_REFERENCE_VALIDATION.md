# AEGIS RandomX reference validation

## Purpose

The native build now has an optional known-answer test for the RandomX C API.
It hashes the upstream reference pair:

- Key: `test key 000`
- Input: `This is a test`
- Expected V1: `639183aae1bf4c9a35884cb46b09cad9175f04efd7684e7262a0ac1c2f0b4e3f`
- Expected V2: `22ec6b861b3eb23686b2efbad69513c967ecfce80983df66c9c5b4fbfb4cdb6f`

The two accepted outputs are the alternatives explicitly used by the upstream RandomX test suite depending on the VM's V2 flag. Any other output fails the test.

## Pinned upstream source

CI builds RandomX from the immutable upstream commit:

`d59ab5814c99799dd9505cb317cbbb9062c11fde`

Source of the vector: `tevador/RandomX/src/tests/tests.cpp`, test_a, at that exact commit.

## CI behavior

The validation workflow builds the upstream RandomX library, installs it into the workflow workspace, configures AEGIS against that exact library, compiles the optional RandomX worker, and runs CTest. The vector test allocates the RandomX light-mode cache and one VM; it does not connect to a pool or submit work.

RandomX light mode still needs roughly 256 MiB of cache memory per initialized cache. This test is for CI correctness and is not a mobile mining recommendation.

## What this proves and does not prove

A passing vector test proves that the linked RandomX implementation returns one of the upstream expected hashes for this known input. A successful build proves that the AEGIS worker compiles against the pinned API.

Neither result proves pool protocol compatibility, valid live jobs, accepted shares, hashrate profitability, payout, or revenue. CI is used only for software validation; it is not a mining host.
