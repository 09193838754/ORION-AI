#!/usr/bin/env python3
"""Run AEGIS checks in Colab and optionally publish a sanitized report."""
import base64, datetime as dt, json, os, pathlib, subprocess, sys, time, urllib.error, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
REPO = os.environ.get("AEGIS_GITHUB_REPO", "09193838754/ORION-AI")
BRANCH = os.environ.get("AEGIS_GITHUB_BRANCH", "feature/aegis-colab-bridge-v2")
TOKEN = os.environ.get("GH_TOKEN", "").strip()

def run_step(name, command, timeout=1800):
    try:
        p = subprocess.run(command, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        return {"name": name, "command": command, "exit_code": p.returncode, "passed": p.returncode == 0, "output_tail": p.stdout[-10000:]}
    except Exception as exc:
        return {"name": name, "command": command, "exit_code": None, "passed": False, "output_tail": f"{type(exc).__name__}: {exc}"}

def upload_report(path, text):
    url = f"https://api.github.com/repos/{REPO}/contents/{path}"
    payload = {"message": "Add Colab validation report", "content": base64.b64encode(text.encode()).decode(), "branch": BRANCH}
    headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer " + TOKEN, "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "AEGIS-Colab-Validation"}
    last_error = None
    for attempt in range(1, 4):
        req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method='PUT')
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                body = json.loads(response.read().decode())
                return {"uploaded": response.status in (200, 201), "http_status": response.status, "path": path, "commit": body.get("commit", {}).get("sha")}
        except urllib.error.HTTPError as exc:
            last_error = {'http_status': exc.code, 'message': exc.read().decode(errors='replace')[:500]}
            if exc.code not in (429, 500, 502, 503, 504): break
        except Exception as exc:
            last_error = {"message": f"{type(exc).__name__}: {exc}"}
        if attempt < 3: time.sleep(attempt * 2)
    return {"uploaded": False, "path": path, "error": last_error}

def version(cmd):
    p = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.stdout.strip()[-300:] if p.returncode == 0 else "unavailable"

now = dt.datetime.now(dt.timezone.utc)
stamp = now.strftime("%Y%m%dT%H%M%SZ")
results = []
results.append(run_step("rust_unit_tests", ["cargo", "test", "--manifest-path", "rust_core/Cargo.toml"]))
results.append(run_step("python_unit_tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]))
results.append(run_step("install_maturin", [sys.executable, "-m", "pip", "install", "-q", "maturin"]))
if results[-1]['passed']:
    results.append(run_step("maturin_release_build", ["maturin", "build", "--release", "--manifest-path", "rust_core/Cargo.toml", "--out", "/tmp/aegis-wheels"]))
else:
    results.append({"name": "maturin_release_build", "passed": False, "exit_code": None, "output_tail": "Skipped: maturin installation failed."})
wheel_dir = pathlib.Path("/tmp/aegis-wheels")
wheel_files = sorted(wheel_dir.glob("*.whl")) if wheel_dir.exists() else []
if wheel_files:
    results.append(run_step("install_rust_python_wheel", [sys.executable, "-m", "pip", "install", "-q", str(wheel_files[-1])]))
    if results[-1]['passed']:
        smoke = "\n".join([
            "from aegis_rust_core import compare_transfer",
            "a=compare_transfer(42161, '0xAbCd', '0x1234', '1000000', 42161, '0xabcd', '0x1234', '1000000')",
            "assert a == ('MATCH', 'ALL_FIELDS_MATCH'), a",
            "b=compare_transfer(42161, '0xabcd', '0x1234', '10', 42161, '0xabcd', '0x1234', '11')",
            "assert b[0] == 'MISMATCH', b",
            "print('Rust/Python binding smoke test: PASS')",
        ])
        results.append(run_step("python_binding_smoke_test", [sys.executable, "-c", smoke]))
    else:
        results.append({"name": "python_binding_smoke_test", "passed": False, "exit_code": None, "output_tail": "Skipped: wheel installation failed."})
else:
    results.append({"name": "python_binding_smoke_test", "passed": False, "exit_code": None, "output_tail": "Skipped: no wheel was built."})
commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
report = {
    "project": "AEGIS / ORION-AI", "report_type": "colab_validation", "generated_at_utc": now.isoformat(),
    "repository": REPO, "tested_branch": BRANCH, "tested_commit": commit.stdout.strip(),
    "runner_python": sys.version.split()[0], "rustc_version": version(["rustc", "--version"]), "cargo_version": version(["cargo", "--version"]),
    "results": results, "overall_passed": bool(results) and all(x.get("passed") for x in results) and commit.returncode == 0,
    "limitations": ["Applies only to the exact tested commit.", "A field comparator is not proof of on-chain inclusion, finality, authorization, or legal entitlement.", "No wallet, private key, signing, transaction submission, custody, or asset movement is used.", "Colab is temporary and not guaranteed 24/7."]
}
report_text = json.dumps(report, ensure_ascii=False, indent=2)
out = ROOT / "colab-validation-result.json"
out.write_text(report_text + "\n", encoding="utf-8")
print(report_text)
if TOKEN:
    report_path = f"reports/colab/validation-{stamp}.json"
    upload = upload_report(report_path, report_text)
    print("\nGitHub upload result:")
    print(json.dumps(upload, ensure_ascii=False))
else:
    print("\nGH_TOKEN missing: report saved locally; GitHub upload skipped.")
print("\nFINAL_STATUS=" + ("PASS" if report["overall_passed"] else "FAIL"))
sys.exit(0 if report["overall_passed"] else 1)
