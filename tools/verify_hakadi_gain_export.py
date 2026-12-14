"""Replay and independently audit the measured gain study in a read-only export."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = Path("successors/hakadi-pulse-gain-v1")
RECEIPT = Path("docs/results/2026/11-28/hakadi-pulse-transfer-verification.json")
PARENT_EXPORT = Path("successors/hakadi-pulse-transfer-v1/results/export-manifest.json")


def files_to_stage(freeze_pin, study_pin):
    freeze = STUDY / "freeze.json"
    need(digest(OWNER / freeze) == freeze_pin, "pinned gain method")
    method = json.loads((OWNER / freeze).read_text())
    need(digest(OWNER / RECEIPT) == method["pulse_receipt_sha256"], "pinned pulse receipt")
    upstream = json.loads((OWNER / RECEIPT).read_text())["files_sha256"]
    need(digest(OWNER / PARENT_EXPORT) == upstream[str(PARENT_EXPORT)], "pinned upstream export")
    files = json.loads((OWNER / PARENT_EXPORT).read_text())["files_sha256"]
    for path, pin in upstream.items():
        need(path not in files or files[path] == pin, f"conflicting antecedent digest {path}")
        files[path] = pin
    files[str(RECEIPT)] = method["pulse_receipt_sha256"]
    files.update({str(STUDY / name): pin for name, pin in method["files_sha256"].items()})
    files[str(freeze)] = freeze_pin
    files[str(STUDY / "results/study.json")] = study_pin
    attempt = STUDY / "results/first-attempt.json"
    files[str(attempt)] = digest(OWNER / attempt)
    for path in (Path(__file__), Path(__file__).with_name("verify_hakadi_alignment_export.py")):
        files[str(path.relative_to(OWNER))] = digest(path)
    return files


def verify(freeze_pin, study_pin, runtimes):
    files = files_to_stage(freeze_pin, study_pin)
    size = 0
    with TemporaryDirectory(prefix="en02-hakadi-gain-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for path, pin in files.items():
            src, dst = OWNER / path, stage / path
            need(src.resolve() == src and src.is_relative_to(OWNER) and dst.resolve().is_relative_to(stage),
                 f"safe export path {path}")
            need(digest(src) == pin, f"unchanged input {path}")
            size += src.stat().st_size
            need(size <= 8 * 1024**2, "bounded hardlinked input stage")
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == pin, f"unchanged staged input {path}")
        need(not (stage / ".git").exists(), "no Git metadata")
        audit = None
        negative = {}
        for action, runtime in runtimes.items():
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), str(STUDY / "run_gain.py"),
                   action, "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=300)
            need(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                need(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "same independent audit")
                cmd[-1] = "0" * 64
                negative[action] = "wrong study pin rejected"
            else:
                need(got.stdout.strip() == study_pin, "byte-identical pulse gain replay")
                cmd[-3] = "0" * 64
                negative[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "wrong pin unexpectedly admitted")
    need(not stage.exists() and all(digest(OWNER / path) == pin for path, pin in files.items()),
         "removed temporary export and unchanged source bytes")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": audit, "wrong_pin_controls": negative, "source_files": len(files),
            "logical_bytes": size, "payload_bytes_copied": 0, "temporary_export_removed": True, "gitless": True,
            "isolation_probes": ["sockets", "DNS", "original workspace reads", "writes", "mkdir"],
            "runtimes": {k: subprocess.check_output([v, "--version"], text=True).strip() for k, v in runtimes.items()},
            "files_sha256": files}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
