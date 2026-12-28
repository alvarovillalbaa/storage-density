"""Replay and audit the Hakadi refinement from a bounded read-only source tree."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/hakadi-common-gain-refinement-v1"
PREDECESSOR = OWNER / "docs/results/2026/12-02/hakadi-common-pulse-gain-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned refinement method")
    method = json.loads(freeze.read_text())
    need(digest(PREDECESSOR) == method["previous_receipt_sha256"], "pinned predecessor receipt")
    files = {OWNER / p: h for p, h in json.loads(PREDECESSOR.read_text())["files_sha256"].items()}
    first = STUDY / "results/first-attempt.json"
    tool = Path(__file__).resolve()
    files.update({PREDECESSOR: method["previous_receipt_sha256"], freeze: freeze_pin,
                  STUDY / "results/study.json": study_pin, first: digest(first), tool: digest(tool)})
    files.update({STUDY / p: h for p, h in method["files_sha256"].items()})
    for src, pin in files.items():
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == pin, "confined verified input")
    size = sum(p.stat().st_size for p in files)
    need(size <= 16 * 1024**2, "bounded hardlinked input stage")

    audit, controls = None, {}
    with TemporaryDirectory(prefix="en02-hakadi-refinement-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, pin in files.items():
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == pin, "pinned staged bytes")
        need(not (stage / ".git").exists(), "no Git metadata")
        entry = str((STUDY / "run_refinement.py").relative_to(OWNER))
        for action, runtime in runtimes.items():
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=600)
            need(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                need(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "pinned raw-source audit")
                cmd[-1] = "0" * 64
                controls[action] = "wrong study pin rejected"
            else:
                need(got.stdout.strip() == study_pin, "byte-identical refinement replay")
                cmd[-3] = "0" * 64
                controls[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "wrong pin unexpectedly admitted")
            print(f"Gitless refinement {action} passed", file=sys.stderr, flush=True)
    need(not Path(tmp).exists() and all(digest(src) == pin for src, pin in files.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": audit, "wrong_pin_controls": controls, "source_files": len(files), "logical_bytes": size,
            "payload_bytes_copied": 0, "temporary_export_removed": True, "gitless": True,
            "isolation_probes": ["sockets", "DNS", "original workspace reads", "writes", "mkdir"],
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()},
            "files_sha256": {str(src.relative_to(OWNER)): h for src, h in files.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
