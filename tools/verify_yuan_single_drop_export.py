"""Replay and audit every known GITT dropout in a Gitless stage."""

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

STUDY = OWNER / "successors/yuan-gitt-single-drop-v1"
PARENT = OWNER / "docs/results/2026/12-02/yuan-gitt-sampling-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned dropout method")
    method = json.loads(freeze.read_bytes())
    parent_pin = method["parent_receipt_sha256"]
    need(digest(PARENT) == parent_pin, "pinned sparse-clock verification")
    files = {OWNER / p: h for p, h in json.loads(PARENT.read_bytes())["files_sha256"].items()}
    first = STUDY / "results/first-attempt.json"
    result = STUDY / "results/study.json.gz"
    verifier = Path(__file__).resolve()
    files.update({PARENT: parent_pin, freeze: freeze_pin, result: study_pin,
                  first: digest(first), verifier: digest(verifier)})
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    size = sum(path.stat().st_size for path in files)
    need(size < 72*1024**2, "bounded input stage")

    with TemporaryDirectory(prefix="en02-yuan-drop-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, expected in files.items():
            relative = src.relative_to(OWNER)
            need(src.resolve() == src and ".git" not in relative.parts and digest(src) == expected, "confined pinned source")
            dst = stage / relative
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == expected, "identical staged source bytes")
        need(not any(stage.rglob(".git")), "Gitless stage")

        def verify_action(action):
            entry = str((STUDY / "run_single_drop.py").relative_to(OWNER))
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=360)
            need(got.returncode == 0, got.stderr)
            if action == "audit":
                proof = json.loads(got.stdout)
                need(proof["status"] == "PASS" and proof["study_sha256"] == study_pin, "pinned independent audit")
                cmd[-1] = "0" * 64
            else:
                need(got.stdout.strip() == study_pin, "byte-identical canonical dropout replay")
                proof = None
                cmd[-3] = "0" * 64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "incorrect pin refused")
            print(f"Gitless GITT single dropout {action} passed", file=sys.stderr, flush=True)
            return proof

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, audit = pool.map(verify_action, ("replay", "audit"))
    need(replay is None and audit is not None and not stage.exists()
         and all(digest(src) == h for src, h in files.items()), "stage removed and inputs retained")
    canonical = gzip.decompress(result.read_bytes())
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "canonical_sha256": sha256(canonical).hexdigest(), "canonical_bytes": len(canonical),
            "byte_identical_canonical_replay": True, "independent_audit": audit,
            "wrong_pin_controls": {"replay": "freeze", "audit": "study"}, "source_files": len(files),
            "logical_bytes": size, "payload_bytes_copied": 0, "gitless": True, "temporary_export_removed": True,
            "denial_probes_per_process": 5, "files_sha256": {str(p.relative_to(OWNER)): h for p, h in files.items()},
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
