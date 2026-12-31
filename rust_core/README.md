# AEGIS Rust Core v0.1

This crate is the first isolated Rust component for deterministic authorization/receipt field comparison.

## Scope
- Compares chain ID, token address, recipient, and raw integer amount.
- Trims whitespace and compares EVM addresses case-insensitively.
- Returns `MATCH`, `MISMATCH`, or `NOT_EVALUABLE` with a reason code.
- Exposes the same function to Python through PyO3.

## Build and test
Requires Rust/Cargo and Python development headers on the build machine.

```bash
cargo test --manifest-path rust_core/Cargo.toml
python -m pip install maturin
cd rust_core
maturin develop --release
```

Python import after a successful local build:

```python
from aegis_rust_core import compare_transfer
status, reason = compare_transfer(
    42161, "0xAbCd", "0x1234", "1000000",
    42161, "0xabcd", "0x1234", "1000000",
)
```

## Safety and limits
This module is a pure comparison helper. It does not access RPC, wallets, keys, files, networks, or databases; it does not sign or submit transactions. A `MATCH` means only that these four supplied fields match after normalization. It is not proof of on-chain inclusion, authorization legitimacy, finality, payment, or legal entitlement. Do not replace the existing Python verifier with this function.

## Integration status
The Rust source and tests are committed as an isolated optional module. It has not yet been compiled, benchmarked, or wired into the production Python path. Keep Python as the authoritative fallback until reproducible tests and benchmarks pass on the target environment.
