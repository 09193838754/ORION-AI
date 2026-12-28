# AEGIS PR19 — Arbitrum known-contract evidence records

These are canonical local evidence tuples used to compute the registry's `source_sha256` fields. The digest fingerprints the tuple below; it is **not** a hash of the remote webpage bytes. Re-check the linked source before relying on a label in production.

## Uniswap V3 pool

```text
AEGIS evidence snapshot v1|chain_id=42161|address=0xc6962004f452be9203591991d15f6b388e09e8d0|label=Uniswap V3 WETH/USDC 0.05% pool|source=https://explorer.bitquery.io/arbitrum/dex_protocol/uniswap_v3|checked_on=2026-12-28
```

SHA-256: `79dd0be62d2d834deb6b0463d63408cb5e070eb685361075a012c330eec9320f`

Additional exact-address reference: https://eyeto.com/dex/arbitrum/0xc6962004f452be9203591991d15f6b388e09e8d0

## Hyperliquid Deposit Bridge 2

```text
AEGIS evidence snapshot v1|chain_id=42161|address=0x2df1c51e09aecf9cacb7bc98cb1742757f163df7|label=Hyperliquid Deposit Bridge 2|source=https://blockscan.com/tx/0x13e1937b07fe034cec2b387401983dc1195136c7732356bd8908c73988c73d64|checked_on=2026-12-28
```

SHA-256: `59e12f1508fc697681e370dfa52e270545385761c0b8cc14e8dae18196821396`

Source transaction label: https://blockscan.com/tx/0x13e1937b07fe034cec2b387401983dc1195136c7732356bd8908c73988c73d64
