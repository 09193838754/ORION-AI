"""Transparent, local proof-of-work reference components for AEGIS."""

from .sha256d import MAX_TARGET, ScanResult, double_sha256, scan_nonce

__all__ = ["MAX_TARGET", "ScanResult", "double_sha256", "scan_nonce"]
