"""Verify the fixed-cutoff bands with separate trace reconstruction."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_continuous_export import OWNER, WORKSPACE, WRAPPER, digest, need

STUDY = OWNER / "successors/hakadi-fixed-cutoff-band-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    need(digest(freeze) == freeze_pin, "pinned cutoff bands freeze")
    method = json.loads(freeze.read_bytes())
    first = STUDY / "results/first-attempt.json"
    files = {WORKSPACE / name: value for name, value in method["binding_sha256"].items()}
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    script = Path(__file__).resolve()
    files.update({freeze: freeze_pin, STUDY / "results/study.json": study_pin, first: digest(first), script: digest(script)})
    for path, expected in files.items():
        need(path.resolve() == path and path.is_relative_to(WORKSPACE) and ".git" not in path.relative_to(WORKSPACE).parts
             and digest(path) == expected, "confined pinned input")
    size = sum(path.stat().st_size for path in files)
    need(size <= 4*1024**2, "bounded input stage")
    with TemporaryDirectory(prefix="en02-hakadi-fixed-cutoff-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, expected in files.items():
            path = stage / src.relative_to(WORKSPACE)
            path.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, path)
            need(digest(path) == expected, "identical staged payload")
        need(not any(stage.rglob(".git")), "Gitless stage")

        def verify_action(action):
            entry = (STUDY / "run_band.py").relative_to(WORKSPACE)
            cmd = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(WORKSPACE), str(entry), action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            output = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=300)
            need(output.returncode == 0, output.stderr)
            if action == "audit":
                proof = json.loads(output.stdout)
                need(proof["status"] == "PASS" and proof["study_sha256"] == study_pin, "pinned independent audit")
                cmd[-1] = "0" * 64
            else:
                need(output.stdout.strip() == study_pin, "byte-identical cutoff bands")
                proof = None
                cmd[-3] = "0" * 64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned" in bad.stderr, "incorrect pin refused")
            return proof

        with ThreadPoolExecutor(max_workers=2) as pool:
            _, audit = pool.map(verify_action, ("replay", "audit"))
    need(audit is not None and not stage.exists() and all(digest(src) == h for src, h in files.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "request_sha256": method["request_sha256"], "byte_identical_replay": True, "independent_audit": audit,
            "wrong_pin_controls": {"replay": "freeze", "audit": "study"}, "source_files": len(files),
            "logical_source_bytes": size, "payload_bytes_copied": 0, "gitless": True,
            "temporary_export_removed": True, "denial_probes_per_process": 5,
            "files_sha256": {str(src.relative_to(WORKSPACE)): h for src, h in files.items()},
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
