#!/usr/bin/env python3
"""Run AEGIS checks in Colab and optionally publish a sanitized result to GitHub."""
import base64
import datetime as dt
import json
import os
import pathlib
import subprocess
import sys
import traceback
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPO = os.environ.get("AEGIS_GITHUB_REPO", "09193838754/ORION-AI")
BRANCH = os.environ.get("AEGIS_GITHUB_BRANCH", "feature/aegis-colab-bridge-v1")
TOKEN = os.environ.get("GH_TOKEN", "").strip()

def run_step(name, command, cwd=ROOT, timeout=1800):
    try:
        p = subprocess.run(command, cwd=cwd, text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=timeout)
        return {"name": name, "command": command, "exit_code": p.returncode,
                "passed": p.returncode == 0, "output_tail": p.stdout[-12000:]}
    except Exception as exc:
        return {"name": name, "command": command, "exit_code": None,
                "passed": False, "output_tail": repr(exc)}

def api_request(url, method="GET", payload=None):
    headers = {"Accept": "application/vnd.github+json",
               "X-GitHub-Api-Version": "2022-11-28",
               "User-Agent": "AEGIS-Colab-Validation"}
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.status, response.read().decode()

now = dt.datetime.now(dt.timezone.utc)
stamp = now.strftime("%Y%m%dT%H%M%SZ")
results = []
results.append(run_step("rust_unit_tests", ["cargo", "test", "--manifest-path", "rust_core/Cargo.toml"]))
results.append(run_step("python_unit_tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]))
results.append(run_step("build_python_extension",
                        [sys.executable, "-m", "pip", "install", "-q", "maturin"]))
if results[-1]["passed"]:
    results.append(run_step("maturin_release_build",
                            ["maturin", "build", "--release", "--manifest-path",
                             "rust_core/Cargo.toml", "--out", "/tmp/aegis-wheels"]))
else:
    results.append({"name": "maturin_release_build", "passed": False,
                    "exit_code": None, "output_tail": "Skipped: maturin installation failed."})

wheel_dir = pathlib.Path("/tmp/aegis-wheels")
wheels = sorted(wheel_dir.glob("*.whl")) if wheel_dir.exists() else []
if wheels:
    results.append(run_step("install_rust_python_wheel",
                            [sys.executable, "-m", "pip", "install", "-q", str(wheels[-1])]))
    if results[-1]["passed"]:
        smoke = (
            "from aegis_rust_core import compare_transfer\n"
            "a=compare_transfer(42161,'0xAbCd','0x1234','1000000',42161,'0xabcd','0x1234','1000000')\n"
            "assert a == ('MATCH','ALL_FIELDS_MATCH'), a\n"
            "b=compare_transfer(42161,'0xabcd','0x1234','10',42161,'0xabcd','0x1234','11')\n"
            "assert b[0] == 'MISMATCH', b\n"
            "print('Rust/Python binding smoke test: PASS')\n"
        )
        results.append(run_step("python_binding_smoke_test", [sys.executable, "-c", smoke]))
else:
    results.append({"name": "python_binding_smoke_test", "passed": False,
                    "exit_code": None, "output_tail": "Skipped: no wheel was built."})

report = {
    "project": "AEGIS / ORION-AI",
    "report_type": "colab_validation",
    "generated_at_utc": now.isoformat(),
    "repository": REPO,
    "tested_branch": BRANCH,
    "tested_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                    text=True, stdout=subprocess.PIPE).stdout.strip(),
    "runner_python": sys.version.split()[0],
    "results": results,
    "overall_passed": bool(results) and all(x.get("passed") for x in results),
    "limitations": [
        "Tests run against this checked-out commit only.",
        "A passing field comparator is not proof of on-chain inclusion or authorization.",
        "No wallet, private key, transaction signing, submission, or asset movement is used.",
        "GitHub upload is attempted only when GH_TOKEN is supplied in Colab Secrets."
    ]
}
report_text = json.dumps(report, ensure_ascii=False, indent=2)
out = ROOT / "colab-validation-result.json"
out.write_text(report_text + "\n", encoding="utf-8")
print(report_text)

if TOKEN:
    path = f"reports/colab/validation-{stamp}.json"
    url = f"https://api.github.com/repos/{REPO}/contents/{path}"
    payload = {"message": f"Add Colab validation report {stamp}",
               "content": base64.b64encode(report_text.encode()).decode(),
               "branch": BRANCH}
    try:
        status, body = api_request(url, method="PUT", payload=payload)
        print(f"\nGitHub report upload: HTTP {status}")
        print(f"Report path: {path}")
        print(f"GitHub API response: {body[:1200]}")
    except Exception as exc:
        print("\nGitHub report upload failed; local report is still available.")
        print(type(exc).__name__ + ": " + str(exc))
else:
    print("\nGH_TOKEN not found. Report saved locally; no GitHub write was attempted.")
