"""Check exact replay and independent certificates from a bounded Gitless stage."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from run_block_bias import FREEZE, HERE, OUT, OWNER, RECEIPT, bind, digest, need, read

sys.path.insert(0, str(OWNER / "tools"))
from verify_yuan_prefix_export import WRAPPER


def verify(freeze_pin, study_pin, runtimes):
    *_, method = bind()
    need(digest(FREEZE) == freeze_pin and read(FREEZE) == method, "pinned shared-offset method")
    result = OUT / "study.json"
    first = OUT / "first-attempt.json"
    files = read(RECEIPT)["files_sha256"] | {str((HERE/n).relative_to(OWNER)): h for n, h in method["files_sha256"].items()}
    files.update({str(p.relative_to(OWNER)): pin for p, pin in (
        (RECEIPT, method["sparse_reading_receipt_sha256"]), (FREEZE, freeze_pin), (result, study_pin), (first, digest(first)))})
    size = 0
    for name in files:
        source = OWNER / name
        need(source.is_relative_to(OWNER) and source.resolve() == source and ".git" not in source.relative_to(OWNER).parts
             and digest(source) == files[name], "confined pinned input")
        size += source.stat().st_size
    need(size < 72*1024**2, "bounded input stage")
    with TemporaryDirectory(prefix="en02-yuan-block-bias-", dir="/private/tmp") as name:
        stage = Path(name)
        for path, digest_pin in files.items():
            destination = stage / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            os.link(OWNER / path, destination)
            need(digest(destination) == digest_pin, "identical staged source bytes")
        need(not any(stage.rglob(".git")), "Gitless stage")
        outputs = {}
        for action, python in runtimes.items():
            entry = str((HERE / "run_block_bias.py").relative_to(OWNER))
            cmd = [python, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            good = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=180)
            need(good.returncode == 0, good.stderr)
            outputs[action] = good.stdout.strip()
            cmd[-1] = "0" * 64
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            need(bad.returncode != 0 and "pinned shared-offset result" in bad.stderr, "incorrect study pin refused")
    audit = json.loads(outputs["audit"])
    need(outputs["replay"] == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
         "exact replay and independent block certificates")
    need(not stage.exists() and all(digest(OWNER / p) == h for p, h in files.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "byte_identical_replay": True, "independent_audit": audit, "gitless": True,
            "wrong_study_pin_rejected_by": list(runtimes), "denial_probes_per_process": 5,
            "source_files": len(files), "logical_bytes": size, "payload_bytes_copied": 0,
            "temporary_export_removed": True, "files_sha256": files,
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
