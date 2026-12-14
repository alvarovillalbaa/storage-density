"""Verify zero-gain alignment envelopes in a bounded Gitless tree."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/hakadi-zero-gain-alignment-v1"
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-continuous-refit-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned alignment-envelope method")
    method = json.loads(freeze.read_bytes())
    pin = method["refit_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned refit receipt")
    predecessor = json.loads(RECEIPT.read_bytes())["files_sha256"]
    first = STUDY / "results/first-attempt.json"
    tool = Path(__file__).resolve()
    files = {**{OWNER / name: h for name, h in predecessor.items()},
             **{STUDY / name: h for name, h in method["files_sha256"].items()},
             RECEIPT: pin, freeze: freeze_pin, first: digest(first),
             STUDY / "results/study.json": study_pin, tool: digest(tool)}
    size = sum(path.stat().st_size for path in files)
    need(size <= 16 * 1024**2, "bounded hardlinked input stage")
    controls = {}
    with TemporaryDirectory(prefix="en02-hakadi-zero-gain-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, h in files.items():
            need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == h, "confined verified input")
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == h, "pinned staged bytes")
        need(not list(stage.rglob(".git")), "Gitless staged tree")
        entry = str((STUDY / "run_alignment_envelope.py").relative_to(OWNER))
        for action, runtime in runtimes.items():
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=360)
            need(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                need(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "same literal-source audit")
                cmd[-1] = "0"*64
                controls[action] = "wrong study pin rejected"
            else:
                need(got.stdout.strip() == study_pin, "byte-identical zero-gain envelope")
                cmd[-3] = "0"*64
                controls[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "wrong hash rejected")
            print(f"Gitless zero-gain alignment {action} passed", file=sys.stderr, flush=True)
    need(not Path(tmp).exists() and all(digest(src) == h for src, h in files.items()), "stage cleared and inputs retained")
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
