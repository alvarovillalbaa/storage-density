"""Verify the frozen Hakadi series-window study in a read-only Gitless tree."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/hakadi-series-window-v1"
SOURCE = OWNER / "docs/results/2026/11-28/hakadi-sodium-voltage-window-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned series method")
    method = json.loads(freeze.read_bytes())
    pin = method["source_receipt_sha256"]
    need(digest(SOURCE) == pin, "pinned source verification")
    parents = json.loads(SOURCE.read_bytes())["files_sha256"]
    first = STUDY / "results/first-attempt.json"
    tool = Path(__file__).resolve()
    files = {**{OWNER / name: h for name, h in parents.items()},
             **{STUDY / name: h for name, h in method["files_sha256"].items()},
             SOURCE: pin, freeze: freeze_pin, first: digest(first),
             STUDY / "results/study.json": study_pin, tool: digest(tool)}
    for path, h in files.items():
        need(path.resolve() == path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
             and digest(path) == h, "confined verified input")
    size = sum(path.stat().st_size for path in files)
    need(size <= 4*1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="en02-hakadi-series-window-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, h in files.items():
            path = stage / src.relative_to(OWNER)
            path.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, path)
            need(digest(path) == h, "pinned staged payload")
        need(not any(stage.rglob(".git")), "Gitless source stage")
        entry = str((STUDY / "run_series.py").relative_to(OWNER))

        def verify_action(action):
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=600)
            need(got.returncode == 0, got.stderr)
            if action == "audit":
                result = json.loads(got.stdout)
                need(result["status"] == "PASS" and result["study_sha256"] == study_pin, "independent series audit")
            else:
                need(got.stdout.strip() == study_pin, "byte-identical series replay")
                result = None
            cmd[-1] = "0"*64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "incorrect study pin refused")
            return result

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, audit = pool.map(verify_action, ("replay", "audit"))
    need(replay is None and audit is not None and not stage.exists()
         and all(digest(path) == h for path, h in files.items()), "stage removed and original hashes retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "byte_identical_replay": True,
            "independent_audit": audit, "wrong_study_pin_rejected_by": ["replay", "audit"], "source_files": len(files),
            "logical_source_bytes": size, "payload_bytes_copied": 0, "gitless": True, "temporary_export_removed": True,
            "denial_probes_per_process": 5, "files_sha256": {str(p.relative_to(OWNER)): h for p, h in files.items()},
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
