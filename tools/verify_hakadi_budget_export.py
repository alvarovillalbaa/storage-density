"""Replay and audit the Hakadi alignment budgets from a bounded source stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/hakadi-alignment-budget-v1"
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-robust-pulse-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned alignment budget method")
    method = json.loads(freeze.read_bytes())
    pin = method["robust_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned robust pulse receipt")
    previous = json.loads(RECEIPT.read_bytes())["files_sha256"]
    first = STUDY / "results/first-attempt.json"
    tool = Path(__file__).resolve()
    files = {**{OWNER / name: h for name,h in previous.items()},
             **{STUDY / name: h for name,h in method["files_sha256"].items()},
             RECEIPT: pin, freeze: freeze_pin, first: digest(first),
             STUDY / "results/study.json": study_pin, tool: digest(tool)}
    for path, h in files.items():
        need(path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
             and path.resolve() == path and digest(path) == h, "confined verified input")
    size = sum(path.stat().st_size for path in files)
    need(size <= 16 * 1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="en02-hakadi-budget-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, h in files.items():
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == h, "pinned staged bytes")
        need(not list(stage.rglob(".git")), "Gitless staged files")

        def check(action, runtime):
            entry = str((STUDY / "run_budget.py").relative_to(OWNER))
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=1800)
            need(got.returncode == 0, got.stderr)
            if action == "audit":
                result = json.loads(got.stdout)
                need(result["status"] == "PASS" and result["study_sha256"] == study_pin, "same proof audit")
                kind, index = "study", -1
            else:
                need(got.stdout.strip() == study_pin, "byte-identical inverse search replay")
                result = None
                kind, index = "freeze", -3
            cmd[index] = "0"*64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "wrong hash rejected")
            print(f"Gitless Hakadi budget {action} passed", file=sys.stderr, flush=True)
            return result, f"wrong {kind} pin rejected"

        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks = {action: pool.submit(check, action, runtime) for action,runtime in runtimes.items()}
            results = {action: task.result() for action,task in tasks.items()}
    need(not stage.exists() and all(digest(src) == h for src,h in files.items()), "stage cleared and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": results["audit"][0], "wrong_pin_controls": {k: v[1] for k,v in results.items()},
            "source_files": len(files), "logical_bytes": size, "payload_bytes_copied": 0,
            "temporary_export_removed": True, "gitless": True, "denial_probes_per_process": 5,
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k,p in runtimes.items()},
            "files_sha256": {str(src.relative_to(OWNER)): h for src,h in files.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
