"""Reproduce the exact GITT forecasts and verify their geometric certificates."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, need

STUDY = OWNER / "successors/yuan-gitt-prefix-bounds-v1"


def digest(path):
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned prefix study")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / p: h for p, h in method["bound_owner_files_sha256"].items()}
    paths.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    first = STUDY / "results/first-attempt.json"
    paths.update({freeze: freeze_pin, STUDY / "results/study.json": study_pin, first: digest(first)})
    size = sum(path.stat().st_size for path in paths)
    need(size <= 58 * 1024**2, "one bounded observed archive and certificates")
    with TemporaryDirectory(prefix="en02-yuan-prefix-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for path, pin in paths.items():
            need(path.resolve() == path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
                 and digest(path) == pin, "confined verified payload")
            target = stage / path.relative_to(OWNER)
            target.parent.mkdir(parents=True, exist_ok=True)
            os.link(path, target)
            need(digest(target) == pin, "same staged input")
        need(not any(stage.rglob(".git")), "Gitless source stage")
        entry = str((STUDY / "run_prefix.py").relative_to(OWNER))

        def verify_action(action):
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=300)
            need(got.returncode == 0, got.stderr)
            report = None
            if action == "audit":
                report = json.loads(got.stdout)
                need(report["status"] == "PASS" and report["study_sha256"] == study_pin, "same independent audit")
                index = -1
            else:
                need(got.stdout.strip() == study_pin, "same recomputed forecast")
                index = -3
            cmd[index] = "0" * 64
            wrong = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(wrong.returncode != 0 and "pinned" in wrong.stderr, "incorrect freeze or outcome pin rejected")
            return report

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, audit = pool.map(verify_action, ("replay", "audit"))
    need(replay is None and audit is not None and not stage.exists()
         and all(digest(path) == pin for path, pin in paths.items()), "stage removed and inputs retained")
    return {
        "status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
        "independent_audit": audit, "wrong_pin_controls": {"replay": "freeze", "audit": "study"},
        "source_files": len(paths), "logical_bytes": size, "payload_bytes_copied": 0, "gitless": True,
        "temporary_export_removed": True, "denial_probes_per_process": 5,
        "files_sha256": {str(p.relative_to(OWNER)): h for p, h in paths.items()},
        "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()},
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
