#!/usr/bin/env python3
"""AEGIS Guardian: safe, read-only health supervisor for CI and Colab runs.

It compiles the modules, runs unit tests, executes the public opportunity scan,
and writes a timestamped health report. It never edits source code, deploys,
contacts prospects, touches wallets, or submits transactions.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT_DIR = ROOT / "reports"
REPORT_PATH = REPORT_DIR / "guardian-health.json"
COMPILE_TARGETS = [
    "scanner.py", "proofflow.py", "intelligence.py", "ingest.py",
    "proofflow_release.py", "rpc_verifier.py", "guardian.py",
]


def run_step(name: str, command: list[str]) -> dict:
    try:
        proc = subprocess.run(
            command, cwd=ROOT, text=True, capture_output=True, timeout=180
        )
        return {
            "name": name,
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout_tail": proc.stdout[-4000:],
            "stderr_tail": proc.stderr[-4000:],
        }
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"name": name, "ok": False, "error": str(exc)}


def main() -> int:
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    compile_result = run_step(
        "python_compile", [sys.executable, "-m", "py_compile", *COMPILE_TARGETS]
    )
    tests_result = run_step(
        "unit_tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]
    )
    scanner_result = run_step(
        "public_opportunity_scan", [sys.executable, "scanner.py", "--out", str(REPORT_DIR)]
    )

    scan_errors = []
    scan_warnings = []
    scan_file = REPORT_DIR / "opportunities.json"
    if scan_file.exists():
        try:
            scan_payload = json.loads(scan_file.read_text(encoding="utf-8"))
            scan_errors = scan_payload.get("errors", [])
            scan_warnings = scan_payload.get("warnings", [])
        except (OSError, json.JSONDecodeError, AttributeError):
            scan_errors = [{"error": "scanner output could not be parsed"}]
    else:
        scan_errors = [{"error": "scanner output file was not created"}]

    scanner_result["ok"] = bool(scanner_result.get("ok")) and not scan_errors
    scanner_result["source_error_count"] = len(scan_errors)
    scanner_result["source_warning_count"] = len(scan_warnings)
    checks = [compile_result, tests_result, scanner_result]
    if not compile_result["ok"] or not tests_result["ok"]:
        overall = "FAIL"
    elif not scanner_result["ok"] or scan_warnings:
        overall = "DEGRADED"
    else:
        overall = "HEALTHY"

    payload = {
        "product": "AEGIS Guardian",
        "version": "0.2.0",
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "overall_status": overall,
        "checks": checks,
        "opportunity_scan": {
            "output_exists": scan_file.exists(),
            "source_errors": scan_errors,
            "source_warnings": scan_warnings,
            "warning": "Leads are unverified opportunities, not customers or income.",
        },
        "safety": {
            "source_mutation": False,
            "auto_deploy": False,
            "outbound_contact": False,
            "wallet_or_transaction_access": False,
            "live_chain_monitoring": False,
            "self_repair_scope": "diagnose and report; no autonomous source-code edits",
        },
    }
    encoded = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    REPORT_PATH.write_text(encoded, encoding="utf-8")
    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    print(json.dumps({"status": overall, "report": str(REPORT_PATH), "sha256": digest}))
    return 1 if overall == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
