"""Strict, transport-independent parser for Monero-style JSON-RPC Stratum messages.

This module only parses newline-delimited messages. It opens no sockets and
never submits shares. Pool target is retained in its native 4-byte form:
it is NOT interchangeable with the RandomX worker's 32-byte target.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Any

_HEX = re.compile(r"^[0-9a-fA-F]+$")
MAX_LINE_BYTES = 64 * 1024
MAX_BLOB_BYTES = 4096


class StratumProtocolError(ValueError):
    pass


@dataclass(frozen=True)
class PoolJob:
    job_id: str
    blob_hex: str
    target_hex_le: str
    seed_hash_hex: str | None
    algorithm: str | None
    height: int | None

    @property
    def nonce_offset(self) -> None:
        """Deliberately unset: blob layouts/nonce offsets vary by algorithm/version."""
        return None

    @property
    def worker_target256_be(self) -> None:
        """Deliberately unset: 4-byte pool target needs consensus-correct conversion."""
        return None


@dataclass(frozen=True)
class LoginSession:
    session_id: str
    job: PoolJob


def _hex_field(value: Any, name: str, *, min_bytes: int, max_bytes: int) -> str:
    if not isinstance(value, str) or len(value) % 2 or not _HEX.fullmatch(value):
        raise StratumProtocolError(f"{name} must be even-length hexadecimal")
    size = len(value) // 2
    if not min_bytes <= size <= max_bytes:
        raise StratumProtocolError(f"{name} length must be {min_bytes}..{max_bytes} bytes")
    return value.lower()


def _job(raw: Any) -> PoolJob:
    if not isinstance(raw, dict):
        raise StratumProtocolError("job must be an object")
    job_id = raw.get("job_id")
    if not isinstance(job_id, str) or not job_id or len(job_id) > 256:
        raise StratumProtocolError("job_id must be a non-empty string up to 256 chars")
    blob = _hex_field(raw.get("blob"), "blob", min_bytes=43, max_bytes=MAX_BLOB_BYTES)
    # Monero-style Stratum commonly sends a 4-byte little-endian target.
    # Preserve it exactly; do not pretend it is a 256-bit target.
    target = _hex_field(raw.get("target"), "target", min_bytes=4, max_bytes=4)
    seed = raw.get("seed_hash")
    if seed is not None:
        seed = _hex_field(seed, "seed_hash", min_bytes=32, max_bytes=32)
    algo = raw.get("algo")
    if algo is not None and (not isinstance(algo, str) or len(algo) > 32):
        raise StratumProtocolError("algo must be a short string")
    height = raw.get("height")
    if height is not None and (isinstance(height, bool) or not isinstance(height, int) or height < 0):
        raise StratumProtocolError("height must be a non-negative integer")
    return PoolJob(job_id, blob, target, seed, algo, height)


def parse_message(line: str | bytes) -> dict[str, Any]:
    if isinstance(line, bytes):
        if len(line) > MAX_LINE_BYTES:
            raise StratumProtocolError("message exceeds 64 KiB limit")
        try:
            line = line.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise StratumProtocolError("message must be UTF-8") from exc
    if not isinstance(line, str) or len(line.encode("utf-8")) > MAX_LINE_BYTES:
        raise StratumProtocolError("message must be UTF-8 text up to 64 KiB")
    try:
        msg = json.loads(line)
    except json.JSONDecodeError as exc:
        raise StratumProtocolError("invalid JSON message") from exc
    if not isinstance(msg, dict):
        raise StratumProtocolError("JSON-RPC message must be an object")
    if "id" not in msg and not isinstance(msg.get("method"), str):
        raise StratumProtocolError("message has neither request id nor method")
    return msg


def parse_login_response(message: dict[str, Any], *, expected_id: int | str = 1) -> LoginSession:
    if message.get("id") != expected_id:
        raise StratumProtocolError("login response id does not match request")
    if message.get("error") not in (None, False):
        raise StratumProtocolError("pool returned a login error")
    result = message.get("result")
    if not isinstance(result, dict) or result.get("status") != "OK":
        raise StratumProtocolError("pool login status is not OK")
    session_id = result.get("id")
    if not isinstance(session_id, str) or not session_id or len(session_id) > 256:
        raise StratumProtocolError("login result has no valid session id")
    return LoginSession(session_id, _job(result.get("job")))


def parse_job_notification(message: dict[str, Any]) -> PoolJob:
    if message.get("method") != "job":
        raise StratumProtocolError("expected a job notification")
    params = message.get("params")
    return _job(params)


def parse_submit_response(message: dict[str, Any], *, expected_id: int | str) -> bool:
    """Interpret a response only; this function never sends a submit request."""
    if message.get("id") != expected_id:
        raise StratumProtocolError("submit response id does not match request")
    if message.get("error") not in (None, False):
        return False
    result = message.get("result")
    return isinstance(result, dict) and result.get("status") == "OK"


def worker_compatibility(job: PoolJob) -> dict[str, Any]:
    """Fail closed until nonce layout and pool-target conversion are implemented."""
    blockers = [
        "pool target is 4-byte little-endian; native worker currently requires a 32-byte threshold",
        "native worker compares a full 256-bit byte sequence, while the audited XMRig RandomX path compares the upper 64-bit hash word against a 64-bit target; these semantics are not interchangeable",
        "nonce offset must be derived and verified for this exact blob/algorithm version",
    ]
    if not job.seed_hash_hex:
        blockers.append("job has no RandomX seed_hash")
    if job.algorithm not in (None, "rx/0", "randomx"):
        blockers.append(f"unsupported algorithm marker: {job.algorithm}")
    return {
        "compatible_for_native_scan": False,
        "worker_target256_be": None,
        "nonce_offset": None,
        "blockers": blockers,
        "notice": "No native scan or share submission is authorized by this parser.",
    }


@dataclass
class StratumJobTracker:
    """Track the active pool job after login, without performing mining I/O.

    Notifications are applied in arrival order. Stratum messages carry no
    universal monotonic job sequence, so this tracker does not guess whether
    an out-of-order notification is stale.
    """
    session: LoginSession | None = None
    current_job: PoolJob | None = None
    generation: int = 0

    def accept_login(self, message: dict[str, Any], *, expected_id: int | str = 1) -> PoolJob:
        session = parse_login_response(message, expected_id=expected_id)
        self.session = session
        self.current_job = session.job
        self.generation += 1
        return session.job

    def accept_notification(self, message: dict[str, Any]) -> bool:
        """Apply a job notification; return True only when the active job changes."""
        if self.session is None:
            raise StratumProtocolError("job notification received before successful login")
        job = parse_job_notification(message)
        if job == self.current_job:
            return False
        self.current_job = job
        self.generation += 1
        return True
