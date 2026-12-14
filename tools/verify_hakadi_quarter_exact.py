"""Replay the exact-match study and audit the observed trace geometry."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_hakadi_alignment_export import OWNER, WRAPPER, need

ROOT = OWNER.parent
STUDY = OWNER/"successors/hakadi-charge-quarter-exact-v1"
FRONTIER = OWNER/"successors/hakadi-charge-quarter-frontier-v1"
TOLERANCE = OWNER/"successors/hakadi-charge-quarter-tolerance-v1"
CRITICAL = OWNER/"successors/hakadi-charge-quarter-tolerance-v1.1"
VOLTAGE_TOLERANCE = OWNER/"successors/hakadi-charge-voltage-tolerance-v1"
POWER_HEADROOM = OWNER/"successors/hakadi-charge-power-headroom-v1"
POWER_RESERVE = OWNER/"successors/hakadi-charge-power-headroom-v1.2"
BIAS_RESERVE = OWNER/"successors/hakadi-charge-bias-reserve-v1"
BIAS_LIMIT = OWNER/"successors/hakadi-charge-bias-limit-v1"
INSTANTANEOUS_GAP = OWNER/"successors/hakadi-charge-instantaneous-gap-v1"
ROLLING_GAP = OWNER/"successors/hakadi-charge-rolling-gap-v1"
ROLLING_SPAN = OWNER/"successors/hakadi-charge-rolling-span-v1"
START_JITTER = OWNER/"successors/hakadi-charge-start-jitter-v1"
CHARGE_HISTORY = OWNER/"successors/hakadi-charge-history-v1.0.1"
POST_2C_COUNT = OWNER/"successors/hakadi-charge-2c-count-v1"
POST_2C_JITTER = OWNER/"successors/hakadi-charge-2c-jitter-v1"
POST_2C_CHANNEL_LAG = OWNER/"successors/hakadi-charge-2c-channel-lag-v1"
POST_2C_PROGRESS = OWNER/"successors/hakadi-charge-2c-progress-v1"
POST_2C_CYCLE_ORIGIN = OWNER/"successors/hakadi-charge-2c-cycle-origin-v1"
POST_2C_ALIGNED_COUNT = OWNER/"successors/hakadi-charge-2c-aligned-count-v1"
POST_2C_ALIGNED_COMPLETE = OWNER/"successors/hakadi-charge-2c-aligned-complete-v1"
POST_2C_WIDENED_ALIGNMENT = OWNER/"successors/hakadi-charge-2c-widened-alignment-v1"
POST_2C_ORIGIN_OFFSET = OWNER/"successors/hakadi-charge-2c-origin-offset-v1"


def digest(path):
    with path.open("rb") as file:
        return file_digest(file,"sha256").hexdigest()


def verify(freeze_pin, study_pin, runtimes, *, study=STUDY, runner="run_exact.py", timeout=540):
    freeze = study/"freeze.json"
    need(digest(freeze)==freeze_pin,"pinned exact-match method")
    method = json.loads(freeze.read_bytes())
    paths = {ROOT/p:h for p,h in method["source_sha256"].items()}
    paths.update({study/n:h for n,h in method["files_sha256"].items()})
    first = study/"results/first-attempt.json"
    paths.update({freeze:freeze_pin,study/"results/study.json":study_pin,first:digest(first)})
    size = sum(path.stat().st_size for path in paths)
    with TemporaryDirectory(prefix="hakadi-quarter-exact-",dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for path,pin in paths.items():
            relative = path.relative_to(ROOT)
            need(path.resolve()==path and ".git" not in relative.parts and digest(path)==pin,"confined verified payload")
            target = stage/relative
            target.parent.mkdir(parents=True,exist_ok=True)
            os.link(path,target)
            need(digest(target)==pin,"same staged input")
        need(not any(stage.rglob(".git")),"Gitless source stage")
        entry = str((study/runner).relative_to(ROOT))

        def verify_action(action):
            cmd = [runtimes[action],"-I","-S","-B","-c",WRAPPER,str(ROOT),entry,action,
                   "--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=timeout)
            need(got.returncode==0,got.stderr)
            report = None
            if action=="audit":
                report = json.loads(got.stdout)
                need(report["status"]=="PASS" and report["study_sha256"]==study_pin,"same literal result")
                index = -1
            else:
                need(got.stdout.strip()==study_pin,"same byte-identical result")
                index = -3
            cmd[index] = "0"*64
            wrong = subprocess.run(cmd,cwd=stage,text=True,capture_output=True,timeout=20)
            need(wrong.returncode!=0 and "pinned" in wrong.stderr,"wrong pin rejected")
            return report

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay,audit = pool.map(verify_action,("replay","audit"))
    need(replay is None and audit is not None and not stage.exists()
         and all(digest(path)==pin for path,pin in paths.items()),"stage removed and inputs retained")
    return {
        "status":"PASS","freeze_sha256":freeze_pin,"study_sha256":study_pin,"exact_replay":True,
        "independent_audit":audit,"wrong_pin_controls":{"replay":"freeze","audit":"study"},
        "source_files":len(paths),"logical_bytes":size,"payload_bytes_copied":0,"gitless":True,
        "temporary_export_removed":True,"denial_probes_per_process":5,
        "files_sha256_from_research_root":{str(p.relative_to(ROOT)):h for p,h in paths.items()},
        "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()},
    }


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    study = cli.add_mutually_exclusive_group()
    study.add_argument("--frontier",action="store_true",help="verify the successor count frontier")
    study.add_argument("--tolerance",action="store_true",help="verify the quarter-current tolerance study")
    study.add_argument("--critical-tolerance",action="store_true",help="verify the minimum quarter-current tolerance")
    study.add_argument("--voltage-tolerance",action="store_true",help="verify the crossover at fixed quarter-current tolerance")
    study.add_argument("--power-headroom",action="store_true",help="verify the maximum charge power around the crossover")
    study.add_argument("--power-reserve",action="store_true",help="verify the crossover at a fixed terminal-power reserve")
    study.add_argument("--bias-reserve",action="store_true",help="verify the reserve under bounded measurement bias")
    study.add_argument("--bias-limit",action="store_true",help="verify the largest independent current bias")
    study.add_argument("--instantaneous-gap",action="store_true",help="verify the minimum instantaneous current mismatch")
    study.add_argument("--rolling-gap",action="store_true",help="verify the minimum moving-average current mismatch")
    study.add_argument("--rolling-span",action="store_true",help="verify the moving-average duration grid")
    study.add_argument("--start-jitter",action="store_true",help="verify the independent start-offset radius")
    study.add_argument("--charge-history",action="store_true",help="verify the history-restricted start radii")
    study.add_argument("--post-2c-count",action="store_true",help="verify the minimum count after 2C discharge")
    study.add_argument("--post-2c-jitter",action="store_true",help="verify the start-offset radii after 2C discharge")
    study.add_argument("--post-2c-channel-lag",action="store_true",help="verify the voltage-to-current lag study")
    study.add_argument("--post-2c-progress",action="store_true",help="verify the traced recharge progress bounds")
    study.add_argument("--post-2c-cycle-origin",action="store_true",help="verify preceding-cycle origin bounds")
    study.add_argument("--post-2c-aligned-count",action="store_true",help="verify the aligned-charge count")
    study.add_argument("--post-2c-aligned-complete",action="store_true",help="verify the complete aligned-charge domain")
    study.add_argument("--post-2c-widened-alignment",action="store_true",help="verify complete alignment with uncertain prefixes")
    study.add_argument("--post-2c-origin-offset",action="store_true",help="verify the minimum opening-charge offset")
    args = cli.parse_args()
    options = {"study":FRONTIER,"runner":"run_frontier.py","timeout":1200} if args.frontier else {}
    if args.tolerance:
        options = {"study":TOLERANCE,"runner":"run_tolerance.py"}
    if args.critical_tolerance:
        options = {"study":CRITICAL,"runner":"run_critical.py"}
    if args.voltage_tolerance:
        options = {"study":VOLTAGE_TOLERANCE,"runner":"run_voltage_tolerance.py"}
    if args.power_headroom:
        options = {"study":POWER_HEADROOM,"runner":"run_headroom.py","timeout":900}
    if args.power_reserve:
        options = {"study":POWER_RESERVE,"runner":"run_reserve_search.py","timeout":900}
    if args.bias_reserve:
        options = {"study":BIAS_RESERVE,"runner":"run_bias_reserve.py","timeout":900}
    if args.bias_limit:
        options = {"study":BIAS_LIMIT,"runner":"run_bias_limit.py","timeout":900}
    if args.instantaneous_gap:
        options = {"study":INSTANTANEOUS_GAP,"runner":"run_instantaneous_gap.py","timeout":1200}
    if args.rolling_gap:
        options = {"study":ROLLING_GAP,"runner":"run_rolling_gap.py","timeout":1200}
    if args.rolling_span:
        options = {"study":ROLLING_SPAN,"runner":"run_rolling_span.py","timeout":1500}
    if args.start_jitter:
        options = {"study":START_JITTER,"runner":"run_start_jitter.py","timeout":1200}
    if args.charge_history:
        options = {"study":CHARGE_HISTORY,"runner":"run_charge_history.py","timeout":1200}
    if args.post_2c_count:
        options = {"study":POST_2C_COUNT,"runner":"run_2c_count.py","timeout":1500}
    if args.post_2c_jitter:
        options = {"study":POST_2C_JITTER,"runner":"run_2c_jitter.py","timeout":1800}
    if args.post_2c_channel_lag:
        options = {"study":POST_2C_CHANNEL_LAG,"runner":"run_channel_lag.py","timeout":1200}
    if args.post_2c_progress:
        options = {"study":POST_2C_PROGRESS,"runner":"run_progress.py","timeout":1200}
    if args.post_2c_cycle_origin:
        options = {"study":POST_2C_CYCLE_ORIGIN,"runner":"run_cycle_origin.py","timeout":1200}
    if args.post_2c_aligned_count:
        options = {"study":POST_2C_ALIGNED_COUNT,"runner":"run_aligned_count.py","timeout":1800}
    if args.post_2c_aligned_complete:
        options = {"study":POST_2C_ALIGNED_COMPLETE,"runner":"run_aligned_complete.py","timeout":1800}
    if args.post_2c_widened_alignment:
        options = {"study":POST_2C_WIDENED_ALIGNMENT,"runner":"run_widened_alignment.py","timeout":1800}
    if args.post_2c_origin_offset:
        options = {"study":POST_2C_ORIGIN_OFFSET,"runner":"run_origin_offset.py","timeout":1200}
    print(json.dumps(verify(args.freeze_sha256,args.study_sha256,
                            {"replay":args.replay_python,"audit":args.audit_python},**options),sort_keys=True,indent=2))
