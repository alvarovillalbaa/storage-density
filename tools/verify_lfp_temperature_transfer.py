"""Verify either frozen temperature-transfer study in a read-only Gitless stage."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDIES = {
    "1.0.0": OWNER / "successors/lfp-temperature-transfer-v1",
    "1.0.1": OWNER / "successors/lfp-temperature-transfer-v1.0.1",
}


def verify(study, freeze_pin, study_pin, runtimes):
    freeze = study / "freeze.json"
    result = study / "results/study.json"
    first = result.with_name("first-attempt.json")
    need(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned temperature proof inputs")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / name: pin for name,pin in method["source_sha256"].items()}
    paths.update({study / name: pin for name,pin in method["files_sha256"].items()})
    here = Path(__file__).resolve()
    paths.update({src: digest(src) for src in (first,here,here.with_name("verify_hakadi_alignment_export.py"))})
    paths.update({freeze: freeze_pin, result: study_pin})
    size = sum(path.stat().st_size for path in paths)
    need(size < 2*1024**2, "bounded hardlinked input stage")
    runner = "run_temperature.py" if study == STUDIES["1.0.0"] else "run_peaks.py"
    entry = str((study / runner).relative_to(OWNER))
    with TemporaryDirectory(prefix="en02-temperature-proof-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src,pin in paths.items():
            path = src.relative_to(OWNER)
            need(src.resolve() == src and ".git" not in path.parts and digest(src) == pin, "verified confined input")
            dst = stage / path
            dst.parent.mkdir(parents=True,exist_ok=True)
            os.link(src,dst)
            need(digest(dst) == pin, "same staged input")
        need(not any(stage.rglob(".git")), "Gitless input stage")

        def action(name):
            cmd = [runtimes[name],"-I","-S","-B","-c",WRAPPER,str(OWNER),entry,name,
                   "--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=90)
            need(got.returncode == 0,got.stderr)
            cmd[-3 if name == "replay" else -1] = "0"*64
            bad = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=20)
            need(bad.returncode != 0 and "pinned temperature" in bad.stderr, "incorrect input pin refused")
            return got.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay,raw = pool.map(action,("replay","audit"))
    audit = json.loads(raw)
    need(replay == audit["study_sha256"] == study_pin and audit["status"] == "PASS", "same exact study and audit")
    need(not stage.exists() and all(digest(src) == pin for src,pin in paths.items()), "stage removed and inputs retained")
    return {"status": "PASS","freeze_sha256": freeze_pin,"study_sha256": study_pin,"exact_replay": True,
            "independent_audit": audit,"gitless": True,"source_files": len(paths),"logical_bytes": size,
            "payload_bytes_copied": 0,"temporary_export_removed": True,"denial_probes_per_process": 5,
            "wrong_pin_controls": {"replay": "freeze","audit": "study"},
            "files_sha256": {str(src.relative_to(OWNER)): pin for src,pin in paths.items()},
            "runtimes": {k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--version",choices=STUDIES,required=True)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(STUDIES[args.version],args.freeze_sha256,args.study_sha256,
                            {"replay": args.replay_python,"audit": args.audit_python}),sort_keys=True,indent=2))
