"""Replay and audit sparse-clock GITT results in a read-only Gitless tree."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_yuan_prefix_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/yuan-gitt-sampling-v1"
PARENT = OWNER / "docs/results/2026/12-02/yuan-gitt-sparse-reading-verification.json"


def manifest(freeze_pin, study_pin):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned sampling method")
    method = json.loads(freeze.read_bytes())
    parent_pin = method["parent_receipt_sha256"]
    need(digest(PARENT) == parent_pin, "pinned one-second forecast receipt")
    files = {OWNER / p: h for p, h in json.loads(PARENT.read_bytes())["files_sha256"].items()}
    first = STUDY / "results/first-attempt.json"
    verifier = Path(__file__).resolve()
    files.update({PARENT: parent_pin, freeze: freeze_pin, STUDY / "results/study.json.gz": study_pin,
                  first: digest(first), verifier: digest(verifier)})
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    for path, expected in files.items():
        need(path.resolve() == path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
             and digest(path) == expected, "confined pinned input")
    return files


def check(stage, action, runtime, freeze_pin, study_pin):
    entry = (STUDY / "run_sampling.py").relative_to(OWNER)
    command = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), str(entry), action,
               "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
    output = subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=360)
    need(output.returncode == 0, output.stderr)
    if action == "audit":
        proof = json.loads(output.stdout)
        need(proof["status"] == "PASS" and proof["study_sha256"] == study_pin, "pinned independent audit")
        command[-1] = "0" * 64
        control = "wrong study pin rejected"
    else:
        need(output.stdout.strip() == study_pin, "byte-identical canonical outcome")
        proof = None
        command[-3] = "0" * 64
        control = "wrong freeze pin rejected"
    rejected = subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=30)
    need(rejected.returncode != 0 and "pinned" in rejected.stderr, "incorrect pins refused")
    print(f"Gitless GITT sampling {action} passed", file=sys.stderr, flush=True)
    return proof, control


def verify(freeze_pin, study_pin, runtimes):
    files = manifest(freeze_pin, study_pin)
    size = sum(path.stat().st_size for path in files)
    need(size <= 72*1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="en02-yuan-sampling-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, expected in files.items():
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == expected, "same staged source bytes")
        need(not any(stage.rglob(".git")), "Gitless stage")
        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks = {action: pool.submit(check, stage, action, runtime, freeze_pin, study_pin)
                     for action, runtime in runtimes.items()}
            outcomes = {action: task.result() for action, task in tasks.items()}
    need(not stage.exists() and all(digest(src) == h for src, h in files.items()), "stage removed and inputs retained")
    canonical = gzip.decompress((STUDY / "results/study.json.gz").read_bytes())
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "canonical_sha256": sha256(canonical).hexdigest(), "canonical_bytes": len(canonical),
            "byte_identical_canonical_replay": True, "independent_audit": outcomes["audit"][0],
            "wrong_pin_controls": {action: outcome[1] for action, outcome in outcomes.items()},
            "source_files": len(files), "logical_bytes": size, "payload_bytes_copied": 0,
            "gitless": True, "temporary_export_removed": True, "denial_probes_per_process": 5,
            "files_sha256": {str(src.relative_to(OWNER)): h for src, h in files.items()},
            "runtimes": {action: subprocess.check_output([p, "--version"], text=True).strip()
                         for action, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
