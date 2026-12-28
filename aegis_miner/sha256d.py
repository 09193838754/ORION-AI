"""Minimal SHA-256d nonce-search kernel.

This is a local reference implementation, not a complete pool miner. It does
not connect to a network, submit shares, access wallets, or create payouts.
The caller must provide an 80-byte-header prefix (the first 76 bytes) and a
valid target obtained from an explicitly authorized source.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib

MAX_TARGET = (1 << 256) - 1
MAX_NONCE = 1 << 32


@dataclass(frozen=True)
class ScanResult:
    found: bool
    nonce: int | None
    digest_hex: str | None
    hashes_checked: int
    next_nonce: int


def double_sha256(data: bytes) -> bytes:
    """Return SHA256(SHA256(data)) as raw 32-byte digest."""
    if not isinstance(data, bytes):
        raise TypeError("data must be bytes")
    return hashlib.sha256(hashlib.sha256(data).digest()).digest()


def scan_nonce(
    header_prefix: bytes,
    target: int,
    start_nonce: int = 0,
    stop_nonce: int = MAX_NONCE,
) -> ScanResult:
    """Search [start_nonce, stop_nonce) for a SHA-256d header below target.

    `header_prefix` must contain the first 76 bytes of an 80-byte header.
    The nonce is encoded as an unsigned 32-bit little-endian integer. Bitcoin
    proof-of-work compares the digest as a little-endian integer.
    """
    if not isinstance(header_prefix, bytes) or len(header_prefix) != 76:
        raise ValueError("header_prefix must be exactly 76 bytes")
    if not isinstance(target, int) or isinstance(target, bool) or not 0 <= target <= MAX_TARGET:
        raise ValueError("target must be an integer in [0, 2**256 - 1]")
    if not isinstance(start_nonce, int) or not isinstance(stop_nonce, int):
        raise TypeError("nonce bounds must be integers")
    if not 0 <= start_nonce <= stop_nonce <= MAX_NONCE:
        raise ValueError("nonce bounds must satisfy 0 <= start <= stop <= 2**32")

    checked = 0
    for nonce in range(start_nonce, stop_nonce):
        digest = double_sha256(header_prefix + nonce.to_bytes(4, "little"))
        checked += 1
        if int.from_bytes(digest, "little") <= target:
            return ScanResult(True, nonce, digest.hex(), checked, nonce + 1)
    return ScanResult(False, None, None, checked, stop_nonce)
