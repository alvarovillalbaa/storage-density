"""Verify the frozen quintic family cover in a confined Gitless source stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/lfp-quintic-exclusion-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze, result = STUDY / "freeze.json", STUDY / "results/study.json"
    need(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned quintic family inputs")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / name: pin for name, pin in method["source_sha256"].items()}
    paths.update({STUDY / name: pin for name, pin in method["files_sha256"].items()})
    here = Path(__file__).resolve()
    paths.update({p: digest(p) for p in (here, result.with_name("first-attempt.json"))})
    paths.update({freeze: freeze_pin, result: study_pin})
    size = sum(path.stat().st_size for path in paths)
    need(size < 4 * 1024**2, "bounded export")
    entry = str((STUDY / "run_family.py").relative_to(OWNER))

    with TemporaryDirectory(prefix="en02-quintic-family-proof-", dir="/private/tmp") as directory:
        stage = Path(directory)
        for src, pin in paths.items():
            path = src.relative_to(OWNER)
            need(src.resolve() == src and ".git" not in path.parts and digest(src) == pin, "confined exact input")
            dst = stage / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == pin, "matching staged bytes")
        need(not any(stage.rglob(".git")), "Gitless export")

        def action(name, freeze_arg=freeze_pin, study_arg=study_pin):
            command = [runtimes[name], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, name,
                       "--freeze-sha256", freeze_arg, "--study-sha256", study_arg]
            return subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=360)

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, raw = pool.map(action, ("replay", "audit"))
        need(replay.returncode == raw.returncode == 0, replay.stderr + raw.stderr)
        audit = json.loads(raw.stdout)
        need(audit["status"] == "PASS" and
             replay.stdout.strip() == audit["study_sha256"] == study_pin, "same exact family outcome")
        bad_freeze = action("replay", freeze_arg="0" * 64)
        bad_outcome = action("audit", study_arg="0" * 64)
        need(bad_freeze.returncode != 0 and "pinned quintic family method" in bad_freeze.stderr
             and bad_outcome.returncode != 0 and "pinned quintic family outcome" in bad_outcome.stderr,
             "incorrect pins refused")

        staged_result = stage / result.relative_to(OWNER)
        changed = json.loads(staged_result.read_bytes())
        certificate = changed["cases"]["quintic_reference"]["certificate"]
        certificate["status"] = "excluded"
        certificate["excluded_fraction_of_apex_rectangle"] = "1/2"
        staged_result.unlink()
        staged_result.write_text(json.dumps(changed), encoding="utf-8")
        changed_pin = digest(staged_result)
        false_coverage = action("audit", study_arg=changed_pin)
        need(changed_pin != study_pin and false_coverage.returncode != 0
             and "an exclusion requires the entire apex rectangle" in false_coverage.stderr,
             "partial coverage rejected even with a matching digest")
    need(not stage.exists() and all(digest(src) == pin for src, pin in paths.items()), "export removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "exact_replay": True,
            "independent_audit": audit, "gitless": True, "source_files": len(paths), "logical_bytes": size,
            "temporary_export_removed": True, "denial_probes_per_process": 5,
            "negative_controls": {"wrong_freeze_and_study_pins": 2, "rehashed_partial_coverage": 1},
            "files_sha256": {str(src.relative_to(OWNER)): pin for src, pin in paths.items()},
            "runtimes": {name: subprocess.check_output([p, "--version"], text=True).strip()
                         for name, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
