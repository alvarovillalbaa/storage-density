"""Check the frozen excess-entropy studies in a read-only Gitless export."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

VERSIONS = {"1.0.0": ("lfp-excess-entropy-v1", "run_entropy.py"),
            "1.1.0": ("lfp-excess-entropy-shape-v1", "run_shape.py")}


def verify(version, freeze_pin, study_pin, runtimes):
    folder, runner = VERSIONS[version]
    study = OWNER / "successors" / folder
    freeze, result = study / "freeze.json", study / "results/study.json"
    need(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned excess entropy inputs")
    method = json.loads(freeze.read_bytes())
    files = {OWNER / name: pin for name, pin in method["source_sha256"].items()}
    files.update({study / name: pin for name, pin in method["files_sha256"].items()})
    here = Path(__file__).resolve()
    for path in (result.with_name("first-attempt.json"), here, here.with_name("verify_hakadi_alignment_export.py")):
        files[path] = digest(path)
    files.update({freeze: freeze_pin, result: study_pin})
    size = sum(path.stat().st_size for path in files)
    need(size < 2*1024**2, "bounded linked export")
    entry = str((study / runner).relative_to(OWNER))
    with TemporaryDirectory(prefix="en02-entropy-proof-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, pin in files.items():
            path = src.relative_to(OWNER)
            need(src.resolve() == src and ".git" not in path.parts and digest(src) == pin, "confined pinned bytes")
            dst = stage / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == pin, "same staged bytes")
        need(not any(stage.rglob(".git")), "Gitless export")

        def action(name):
            cmd = [runtimes[name], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, name,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            proc = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=90)
            need(proc.returncode == 0, proc.stderr)
            cmd[-3 if name == "replay" else -1] = "0" * 64
            negative = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=20)
            need(negative.returncode != 0 and "pinned excess entropy" in negative.stderr, "incorrect pin refused")
            return proc.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, raw = pool.map(action, ("replay", "audit"))
    audit = json.loads(raw)
    need(replay == audit["study_sha256"] == study_pin and audit["status"] == "PASS", "exact replay and audit")
    need(not stage.exists() and all(digest(src) == pin for src, pin in files.items()), "export removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": audit, "gitless": True, "source_files": len(files), "logical_bytes": size,
            "payload_bytes_copied": 0, "temporary_export_removed": True, "denial_probes_per_process": 5,
            "wrong_pin_controls": {"replay": "freeze", "audit": "study"},
            "files_sha256": {str(src.relative_to(OWNER)): pin for src, pin in files.items()},
            "runtimes": {name: subprocess.check_output([p, "--version"], text=True).strip() for name,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version", choices=VERSIONS, required=True)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.version, args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
