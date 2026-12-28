"""Transparent, local proof-of-work reference components for AEGIS."""

from .sha256d import ScanResult, double_sha256, scan_nonce

__all__ = ["ScanResult", "double_sha256", "scan_nonce"]
