"""Replay and audit the cross-owner cutoff request in a read-only source stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

WORKSPACE = OWNER.parent
STUDY = OWNER / "successors/hakadi-continuous-cutoff-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned continuous-cutoff freeze")
    method = json.loads(freeze.read_bytes())
    first = STUDY / "results/first-attempt.json"
    paths = {**{WORKSPACE / p: h for p, h in method["binding_sha256"].items()},
             **{STUDY / p: h for p, h in method["files_sha256"].items()},
             freeze: freeze_pin, STUDY / "results/study.json": study_pin, first: digest(first)}
    for p, h in paths.items():
        need(p.resolve() == p and p.is_relative_to(WORKSPACE) and ".git" not in p.relative_to(WORKSPACE).parts
             and digest(p) == h, "confined verified payload")
    size = sum(p.stat().st_size for p in paths)
    need(size < 4*1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="en02-continuous-cutoff-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, h in paths.items():
            path = stage / src.relative_to(WORKSPACE)
            path.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, path)
            need(digest(path) == h, "same staged input")
        need(not any(stage.rglob(".git")), "Gitless source stage")
        entry = str((STUDY / "run_cutoff.py").relative_to(WORKSPACE))

        def verify_action(action):
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(WORKSPACE), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=300)
            need(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                need(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "verified independent quadrature")
            else:
                need(got.stdout.strip() == study_pin, "byte-identical replay")
                audit = None
            cmd[-1] = "0"*64
            wrong = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(wrong.returncode != 0 and "pinned" in wrong.stderr, "incorrect study pin refused")
            return audit

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, audit = pool.map(verify_action, ("replay", "audit"))
    need(replay is None and audit is not None and not stage.exists()
         and all(digest(p) == h for p, h in paths.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "byte_identical_replay": True,
            "independent_audit": audit, "wrong_study_pin_rejected_by": ["replay", "audit"], "source_files": len(paths),
            "logical_source_bytes": size, "payload_bytes_copied": 0, "gitless": True, "temporary_export_removed": True,
            "denial_probes_per_process": 5, "files_sha256": {str(p.relative_to(WORKSPACE)): h for p, h in paths.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
