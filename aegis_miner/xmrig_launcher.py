"""Launch the audited XMRig RandomX backend under explicit operator control.

AEGIS supervises configuration and resource limits; XMRig owns Stratum,
job updates, nonce handling, share submission, and pool acceptance.
No mining starts on import.
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
from urllib.parse import urlsplit


def validate_pool(value: str) -> str:
    if not isinstance(value, str) or not value or any(c.isspace() for c in value):
        raise ValueError("pool must be host:port or stratum+tcp(s)://host:port")
    candidate = value if "://" in value else "stratum+tcp://" + value
    parsed = urlsplit(candidate)
    if parsed.scheme not in {"stratum+tcp", "stratum+ssl", "stratum+tls"}:
        raise ValueError("pool scheme must be stratum+tcp, stratum+ssl, or stratum+tls")
    if not parsed.hostname or parsed.port is None or parsed.path not in ("", "/"):
        raise ValueError("pool must contain a hostname and valid port only")
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("credentials and query strings are not allowed in pool URL")
    return f"{parsed.hostname}:{parsed.port}"


def build_command(binary: str, pool: str, wallet: str, threads: int,
                  tls: bool = False, max_cpu_percent: int = 50) -> list[str]:
    if not isinstance(wallet, str) or not re.fullmatch(r"[A-Za-z0-9]{50,120}", wallet):
        raise ValueError("wallet address format is invalid")
    if isinstance(threads, bool) or not 1 <= threads <= (os.cpu_count() or 1):
        raise ValueError("threads must be within this device's CPU count")
    if isinstance(max_cpu_percent, bool) or not 1 <= max_cpu_percent <= 100:
        raise ValueError("max_cpu_percent must be between 1 and 100")
    endpoint = validate_pool(pool)
    command = [
        binary, "--algo=rx/0", "--coin=monero", "--url=" + endpoint,
        "--user=" + wallet, "--pass=x", "--threads=" + str(threads),
        "--cpu-max-threads-hint=" + str(max_cpu_percent),
        "--print-time=30", "--no-color",
    ]
    if tls or pool.startswith(("stratum+ssl://", "stratum+tls://")):
        command.append("--tls")
    return command


def main() -> int:
    parser = argparse.ArgumentParser(description="AEGIS supervised XMRig RandomX launcher")
    parser.add_argument("--binary", default=os.environ.get("AEGIS_XMRIG", "xmrig"))
    parser.add_argument("--pool", default=os.environ.get("AEGIS_POOL"))
    parser.add_argument("--wallet", default=os.environ.get("AEGIS_WALLET"))
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--max-cpu-percent", type=int, default=50)
    parser.add_argument("--tls", action="store_true")
    args = parser.parse_args()
    if not args.pool or not args.wallet:
        parser.error("provide --pool and --wallet (or AEGIS_POOL and AEGIS_WALLET)")
    binary = shutil.which(args.binary) if os.path.sep not in args.binary else args.binary
    if not binary or not os.path.isfile(binary):
        parser.error("XMRig executable not found; install a trusted official XMRig build first")
    try:
        command = build_command(binary, args.pool, args.wallet, args.threads,
                                args.tls, args.max_cpu_percent)
    except ValueError as exc:
        parser.error(str(exc))
    print("AEGIS: launching XMRig RandomX on explicitly supplied hardware and pool.")
    print("AEGIS: stop with Ctrl+C; monitor accepted/rejected shares in XMRig output.")
    try:
        return subprocess.call(command)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
