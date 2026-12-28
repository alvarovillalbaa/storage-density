"""Replay the first trace-power result and audit it with the versioned correction."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from verify_hakadi_continuous_export import OWNER, WORKSPACE, WRAPPER, digest, need

STUDY = OWNER/"successors/hakadi-persistence-power-v1"
ADAPTER = STUDY/"audit-v1.0.1"
FAILED = OWNER/"docs/results/2026/12-02/hakadi-persistence-power-first-audit.json"


def verify(replay_python,audit_python):
    pins = json.loads((ADAPTER/"protocol.json").read_bytes())
    seal = STUDY/"freeze.json"
    result = STUDY/"results/study.json"
    need(digest(seal)==pins["freeze_sha256"] and digest(result)==pins["study_sha256"],"pinned frozen study")
    frozen = json.loads(seal.read_bytes())
    failed = json.loads(FAILED.read_bytes())
    need(failed["status"]=="FAILED" and failed["freeze_sha256"]==pins["freeze_sha256"]
         and failed["study_sha256"]==pins["study_sha256"],"preserved first audit failure")
    extras = (FAILED,ADAPTER/"audit_v101.py",ADAPTER/"protocol.json",Path(__file__).resolve(),STUDY/"results/first-attempt.json")
    files = {WORKSPACE/p:h for p,h in frozen["binding_sha256"].items()}
    files.update({STUDY/p:h for p,h in frozen["files_sha256"].items()})
    files.update({p:digest(p) for p in extras})
    files.update({seal:pins["freeze_sha256"],result:pins["study_sha256"]})
    size = sum(p.stat().st_size for p in files)
    need(size<=4*1024**2,"bounded hardlinked input stage")
    with TemporaryDirectory(prefix="en02-trace-power-audit-",dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for path,h in files.items():
            need(path.resolve()==path and path.is_relative_to(WORKSPACE) and ".git" not in path.relative_to(WORKSPACE).parts
                 and digest(path)==h,"confined checked input")
            dst = stage/path.relative_to(WORKSPACE)
            dst.parent.mkdir(parents=True,exist_ok=True)
            os.link(path,dst)
            need(digest(dst)==h,"same staged payload")
        need(not any(stage.rglob(".git")),"Gitless staged files")

        def action(task):
            python,entry,extra = task
            cmd = [python,"-I","-S","-B","-c",WRAPPER,str(WORKSPACE),str(entry.relative_to(WORKSPACE)),*extra,
                   "--freeze-sha256",pins["freeze_sha256"],"--study-sha256",pins["study_sha256"]]
            got = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=300)
            need(got.returncode==0,got.stderr)
            if extra:
                need(got.stdout.strip()==pins["study_sha256"],"byte-identical first result")
                out=None
            else:
                out=json.loads(got.stdout)
                need(out["status"]=="PASS" and out["audit_version"]==pins["version"]
                     and out["study_sha256"]==pins["study_sha256"],"independent trace-power certificate")
            cmd[-1]="0"*64
            wrong=subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=30)
            need(wrong.returncode!=0 and "pinned" in wrong.stderr,"wrong outcome pin refused")
            return out

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay,audit=pool.map(action,((replay_python,STUDY/"run_cutoff.py",["replay"]),
                                           (audit_python,ADAPTER/"audit_v101.py",[])))
    need(replay is None and audit is not None and not stage.exists() and all(digest(p)==h for p,h in files.items()),
         "stage removed and inputs retained")
    return {"status":"PASS","freeze_sha256":pins["freeze_sha256"],"study_sha256":pins["study_sha256"],
            "byte_identical_replay":True,"independent_audit":audit,"first_audit_failed":True,
            "gitless":True,"temporary_export_removed":True,"denial_probes_per_process":5,
            "wrong_study_pin_rejected_by":["replay","audit"],"source_files":len(files),"logical_source_bytes":size,
            "files_sha256":{str(p.relative_to(WORKSPACE)):h for p,h in files.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip()
                        for k,p in (("replay",replay_python),("audit",audit_python))}}


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",required=True)
    args=cli.parse_args()
    print(json.dumps(verify(args.replay_python,args.audit_python),sort_keys=True,indent=2))
