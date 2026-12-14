"""Verify the differential LFP heat design in a network-denied Gitless export."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, digest, need

STUDY = OWNER / "successors/lfp-calorimetry-pair-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze, result = STUDY / "freeze.json", STUDY / "results/study.json"
    need(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned calorimetry inputs")
    method = json.loads(freeze.read_bytes())
    paths = {OWNER / name: pin for name,pin in method["source_sha256"].items()}
    paths.update({STUDY / n: h for n,h in method["files_sha256"].items()})
    here = Path(__file__).resolve()
    first = result.with_name("first-attempt.json")
    paths.update({p:digest(p) for p in (here, here.with_name("verify_hakadi_alignment_export.py"), first)})
    paths.update({freeze:freeze_pin, result:study_pin})
    size = sum(path.stat().st_size for path in paths)
    need(size < 4*1024**2, "bounded input stage")
    entry = str((STUDY / "run_calorimetry.py").relative_to(OWNER))
    with TemporaryDirectory(prefix="en02-calorimetry-proof-",dir="/private/tmp") as directory:
        stage = Path(directory)
        for src,pin in paths.items():
            path = src.relative_to(OWNER)
            need(src.resolve() == src and ".git" not in path.parts and digest(src) == pin, "confined exact input")
            dst = stage / path
            dst.parent.mkdir(parents=True,exist_ok=True)
            os.link(src,dst)
            need(digest(dst) == pin, "matching staged bytes")
        need(not any(stage.rglob(".git")), "Gitless export")

        def action(name, freeze_arg=freeze_pin, study_arg=study_pin):
            command = [runtimes[name],"-I","-S","-B","-c",WRAPPER,str(OWNER),entry,name,
                       "--freeze-sha256",freeze_arg,"--study-sha256",study_arg]
            return subprocess.run(command,cwd=stage,text=True,capture_output=True,timeout=120)

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay,raw = pool.map(action,("replay","audit"))
        need(replay.returncode == raw.returncode == 0, replay.stderr+raw.stderr)
        audit = json.loads(raw.stdout)
        need(audit["status"] == "PASS" and replay.stdout.strip() == audit["study_sha256"] == study_pin,
             "identical captured bytes and independently verified design")
        bad_freeze = action("replay",freeze_arg="0"*64)
        bad_result = action("audit",study_arg="0"*64)
        need(bad_freeze.returncode != 0 and "pinned calorimetry method" in bad_freeze.stderr
             and bad_result.returncode != 0 and "pinned calorimetry result" in bad_result.stderr, "incorrect pins refused")

        dst = stage / result.relative_to(OWNER)
        changed = json.loads(dst.read_bytes())
        changed["results"]["0"]["witness"]["guaranteed_separation_J_mol"] = "0"
        dst.unlink()
        dst.write_text(json.dumps(changed),encoding="utf-8")
        bad = action("audit",study_arg=digest(dst))
        need(bad.returncode != 0 and "attaining guaranteed separation readback" in bad.stderr,
             "independent audit rejects a rehashed invalid heat witness")
    need(not stage.exists() and all(digest(src) == pin for src,pin in paths.items()), "export removed and inputs retained")
    return {"status":"PASS", "freeze_sha256":freeze_pin, "study_sha256":study_pin, "exact_replay":True,
            "independent_audit":audit, "gitless":True, "source_files":len(paths), "logical_bytes":size,
            "payload_bytes_copied":0, "temporary_export_removed":True, "denial_probes_per_process":5,
            "negative_controls":{"wrong_freeze_and_study_pins":2,"rehashed_invalid_heat_witness":1},
            "files_sha256":{str(src.relative_to(OWNER)):pin for src,pin in paths.items()},
            "runtimes":{name:subprocess.check_output([p,"--version"],text=True).strip() for name,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256,args.study_sha256,
                            {"replay":args.replay_python,"audit":args.audit_python}),sort_keys=True,indent=2))
