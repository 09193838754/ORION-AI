#!/usr/bin/env python3
"""Build a customer-reviewable AEGIS ProofFlow package from supplied CSV/JSON."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from typing import Any
from intelligence import analyze
from ingest import load_rows

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def markdown_report(report: dict[str, Any], auth_file: Path, receipt_file: Path) -> str:
    counts = report["reconciliation_counts"]
    lines = [
        "# AEGIS ProofFlow — Evidence Reconciliation Report", "",
        "> Scope: compares operator-supplied records only. Not live-chain verification, an audit opinion, or proof of governance legitimacy.", "",
        "## Run summary", "",
        f"- Product: {report['product']} v{report['version']}",
        "- Network scope: Arbitrum One (chain ID 42161)",
        f"- Authorization rows: {report['input_summary']['authorization_rows']}",
        f"- Receipt rows: {report['input_summary']['receipt_rows']}",
        f"- Orphan receipt hashes: {report['input_summary']['orphan_receipt_hashes']}",
        f"- Receipt rows missing transaction hash: {report['input_summary']['receipt_rows_missing_tx_hash']}",
        f"- Matched-field share: {report['verified_share_pct'] if report['verified_share_pct'] is not None else 'N/A'}%",
        "- Live-chain verification: No", "", "## Reconciliation outcomes", "",
        "| Status | Count |", "|---|---:|",
    ]
    for status, count in counts.items():
        lines.append(f"| {status} | {count} |")
    lines += ["", "## Human review queue", ""]
    if not report["triage_queue"]:
        lines.append("No exceptions were generated from the supplied inputs.")
    else:
        lines += ["| Priority | Status | Transaction hash | Reason / next step |", "|---|---|---|---|"]
        for item in report["triage_queue"]:
            tx = item.get("tx_hash") or "(missing)"
            why = "; ".join(str(x) for x in item.get("why", []))
            action = item.get("recommended_action", "")
            safe = (why + " — " + action).replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {item['priority']} | {item['status']} | {tx} | {safe} |")
    lines += [
        "", "## Source files", "",
        f"- Authorizations: {auth_file.name} (SHA-256 {sha256_file(auth_file)})",
        f"- Receipts: {receipt_file.name} (SHA-256 {sha256_file(receipt_file)})",
        "", "## Interpretation limits", "",
        "- VERIFIED means supplied fields match under deterministic rules; it does not establish governance legitimacy.",
        "- UNKNOWN means no receipt row was supplied; it is not proof of non-payment.",
        "- ORPHAN_RECEIPT is an exception for human investigation, not proof of misconduct.",
        "- ORPHAN_RECEIPT_NOT_EVALUABLE identifies a receipt row without a transaction hash; it cannot be matched and requires source-record review.",
        "- Triage scores are review priorities, not fraud probabilities.",
        "- Report fingerprints do not prove source authenticity.",
        "", "## Data handling", "",
        "Use sanitized, minimum-necessary records. Never include private keys, seed phrases, passwords, personal data, or signing credentials.", ""
    ]
    return "\n".join(lines)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--authorizations", required=True, help="Sanitized authorization CSV or JSON")
    parser.add_argument("--receipts", required=True, help="Sanitized receipt CSV or JSON")
    parser.add_argument("--out-dir", default="aegis-proof-package")
    args = parser.parse_args()
    auth_path, receipt_path = Path(args.authorizations), Path(args.receipts)
    for path in (auth_path, receipt_path):
        if not path.is_file():
            parser.error(f"input file does not exist: {path}")
    try:
        auth = load_rows(auth_path, "authorizations")
        receipts = load_rows(receipt_path, "receipts")
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        parser.error(str(exc))
    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    report = analyze(auth, receipts)
    json_path, md_path = out / "report.json", out / "report.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(markdown_report(report, auth_path, receipt_path), encoding="utf-8")
    (out / "SHA256SUMS.txt").write_text(
        f"{sha256_file(json_path)}  report.json\n{sha256_file(md_path)}  report.md\n", encoding="utf-8")
    print(json.dumps({"output_dir": str(out), "json_report": str(json_path),
        "markdown_report": str(md_path), "checksum_file": str(out / "SHA256SUMS.txt"),
        "review_queue_items": len(report["triage_queue"]), "live_chain_verification": False}))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
