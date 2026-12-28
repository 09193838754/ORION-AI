# AEGIS cloud validation

The `aegis-native-validation.yml` workflow runs on pushes to
`feature/aegis-virtual-100-core-orchestrator-v1` and can also be started manually.

It runs the Python unit tests, compiles the native C++ worker, and executes a
bounded local smoke test on a GitHub-hosted runner.

This is validation only. It does not connect to a mining pool, submit shares,
access wallets, or generate payouts. Virtual scheduling slots are not physical CPU cores.
