"""Verify composition-bias gain brackets in a Gitless, network-denied export."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/lfp-calorimetry-composition-bias-v1.0.2"


def verify(freeze_pin, study_pin, runtimes):
    freeze, result = STUDY / "freeze.json", STUDY / "results/study.json"
    need(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned composition study")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / name: pin for name, pin in method["source_sha256"].items()}
    paths.update({STUDY / name: pin for name, pin in method["files_sha256"].items()})
    for path in (Path(__file__).resolve(), result.with_name("first-attempt.json")):
        paths[path] = digest(path)
    paths.update({freeze: freeze_pin, result: study_pin})
    size = sum(path.stat().st_size for path in paths)
    need(size < 8 * 1024**2, "bounded composition export")
    entry = str((STUDY / "run_verified.py").relative_to(OWNER))
    with TemporaryDirectory(prefix="en02-composition-proof-", dir="/private/tmp") as directory:
        stage = Path(directory)
        for src, pin in paths.items():
            path = src.relative_to(OWNER)
            need(src.resolve() == src and ".git" not in path.parts and digest(src) == pin, "confined verified member")
            dst = stage / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            need(digest(dst) == pin, "matching export bytes")
        need(not any(stage.rglob(".git")), "Gitless composition export")

        def action(name, freeze_arg=freeze_pin, study_arg=study_pin):
            command = [runtimes[name], "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, name,
                       "--freeze-sha256", freeze_arg, "--study-sha256", study_arg]
            return subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=420)

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, raw = pool.map(action, ("replay", "audit"))
        need(replay.returncode == raw.returncode == 0, replay.stderr + raw.stderr)
        audit = json.loads(raw.stdout)
        need(replay.stdout.strip() == audit["study_sha256"] == study_pin and audit["status"] == "PASS",
             "exact composition replay and independent gain proof")
        bad_freeze = action("replay", freeze_arg="0"*64)
        bad_study = action("audit", study_arg="0"*64)
        need(bad_freeze.returncode != 0 and "pinned composition method" in bad_freeze.stderr
             and bad_study.returncode != 0 and "pinned composition result" in bad_study.stderr,
             "incorrect method and result pins refused")

        staged = stage / result.relative_to(OWNER)
        changed = json.loads(staged.read_bytes())
        changed["allocation"]["1"]["best_gain_halfwidth_supremum"] = ["0.01", "0.01001"]
        staged.unlink()
        staged.write_text(json.dumps(changed), encoding="utf-8")
        bad_bracket = action("audit", study_arg=digest(staged))
        need(bad_bracket.returncode != 0 and "independent all-grid exclusion at claimed upper gain" in bad_bracket.stderr,
             "incorrect upper gain refused with a matching digest")
    need(not stage.exists() and all(digest(src) == pin for src, pin in paths.items()), "export removed")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "exact_replay": True, "independent_audit": audit, "gitless": True, "logical_bytes": size,
            "source_files": len(paths), "temporary_export_removed": True, "payload_bytes_copied": 0,
            "denial_probes_per_process": 5, "negative_controls": {"wrong_pins": 2, "rehashed_false_upper_gain": 1},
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
