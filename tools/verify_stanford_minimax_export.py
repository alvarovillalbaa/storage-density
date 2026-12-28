"""Verify the sealed Stanford temperature comparison from a Gitless stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_yuan_prefix_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/stanford-thermal-minimax-v1"
RECEIPT = OWNER / "docs/results/2026/11-27/stanford-intermediate-rate-verification.json"
EXPORT = OWNER / "successors/stanford-intermediate-rate-v1/results/export-manifest.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned thermal minimax method")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / p: h for p, h in method["source_sha256"].items()}
    paths.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    first = STUDY / "results/first-attempt.json"
    paths.update({freeze: freeze_pin, STUDY / "results/study.json": study_pin, first: digest(first),
                  RECEIPT: method["producer_receipt_sha256"], EXPORT: method["producer_manifest_sha256"]})
    for path in (Path(__file__).resolve(), OWNER / "tools/verify_yuan_prefix_export.py",
                 OWNER / "tools/verify_hakadi_alignment_export.py"):
        paths[path] = digest(path)
    size = sum(path.stat().st_size for path in paths)
    need(size <= 8*1024**2, "bounded observed archives and certificates")
    with TemporaryDirectory(prefix="en02-stanford-minimax-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for path, pin in paths.items():
            need(path.resolve() == path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
                 and digest(path) == pin, "confined verified payload")
            dst = stage / path.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(path, dst)
            need(digest(dst) == pin, "same staged input")
        need(not any(stage.rglob(".git")), "Gitless source stage")
        entry = str((STUDY / "run_minimax.py").relative_to(OWNER))

        def verify_action(action):
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=120)
            need(got.returncode == 0, got.stderr)
            cmd[-3 if action == "replay" else -1] = "0"*64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned thermal minimax" in bad.stderr, "incorrect pin rejected")
            return got.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action, ("replay", "audit"))
    audit = json.loads(independent)
    need(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
         "byte-identical replay and independent exact audit")
    need(not stage.exists() and all(digest(src) == h for src, h in paths.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "byte_identical_replay": True, "independent_audit": audit, "gitless": True,
            "wrong_pin_controls": {"replay": "freeze", "audit": "study"}, "denial_probes_per_process": 5,
            "source_files": len(paths), "logical_source_bytes": size, "payload_bytes_copied": 0,
            "temporary_export_removed": True, "files_sha256": {str(src.relative_to(OWNER)): h for src, h in paths.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    report = verify(args.freeze_sha256, args.study_sha256, {"replay": args.replay_python, "audit": args.audit_python})
    print(json.dumps(report, sort_keys=True, indent=2))
