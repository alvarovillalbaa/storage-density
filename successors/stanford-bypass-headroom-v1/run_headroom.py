"""Freeze and replay sharp headroom for the guarded Stanford comparison."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

from headroom import classify, study, voltage_model

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-bypass-guard-v1")
RECEIPT = OWNER/"docs/results/2026/11-26/stanford-bypass-guard-verification.json"
FILES = ("README.md","protocol.json","headroom.py","run_headroom.py","audit_headroom.py","tests/test_headroom.py")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def bind(plan):
    check(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned guard receipt")
    receipt = read(RECEIPT)
    check(receipt["status"] == "PASS" and receipt["source"]["dataset_doi"] == plan["dataset_doi"], "same data source")
    for file,pin in receipt["files_sha256"].items():
        check(digest(OWNER/file) == pin, f"unchanged guarded evidence {file}")
    for file,pin in read(PARENT/"freeze.json")["files_sha256"].items():
        check(digest(PARENT/file) == pin, f"unchanged guard method {file}")
    spec = importlib.util.spec_from_file_location("guard_parent", PARENT/"run_guard.py")
    guard = importlib.util.module_from_spec(spec)
    sys.path.insert(0,str(PARENT))
    try:
        spec.loader.exec_module(guard)
        parent_plan = read(PARENT/"protocol.json")
        _,(series,chain,_),_ = guard.bind(parent_plan)
    finally:
        sys.path.pop(0)
    check(all(plan[k] == parent_plan[p] for k,p in (
        ("cutoff_V","cell_floor_V"),("bias_halfwidths_V","error_halfwidths_V"),
        ("drops_V","bypass_drops_V"),("bus_floors_V","bus_floors_V"))), "same guard scenarios")
    return series,chain,read(PARENT/"results/study.json")


def summarize(rows, plan):
    return {error:{floor:{drop: {
        "counts":Counter(r["by_bias_V"][error]["drops_V"][drop]["floors_V"][floor]["label"] for r in rows),
        "parent_unresolved":Counter(r["by_bias_V"][error]["drops_V"][drop]["floors_V"][floor]["label"]
            for r in rows if r["by_bias_V"][error]["drops_V"][drop]["floors_V"][floor]["parent_label"] == "unresolved")
        } for drop in plan["drops_V"]} for floor in plan["bus_floors_V"]} for error in plan["bias_halfwidths_V"]}


def analyze(plan, bound, pin):
    series,chain,parent = bound
    prior,original,_ = chain.bind(read(series.PARENT/"protocol.json"))
    source,_ = chain.profiles(prior,original)
    rows = []
    low = Q(plan["cutoff_V"])
    drops = list(map(Q,plan["drops_V"]))
    for row in parent["cases"]:
        conditions = row["ambient_C"],row["rate_C"]
        profiles = {k:source[label,k][conditions].profile for label,k in sorted(source) if label == row["model"]}
        check(set(profiles) == set(range(1,7)) and all(p.charge[0] == 0 and min(p.volts) > 0 for p in profiles.values()),
              "six positive-voltage observed profiles")
        at = voltage_model(profiles)
        outputs = {}
        for error in plan["bias_halfwidths_V"]:
            old = row["by_error_V"][error]
            early = {int(k):Q(v) for k,v in old["early_cutoff_Ah"].items()}
            late = {int(k):Q(v) for k,v in old["latest_cutoff_Ah"].items()}
            stats,points,spans = study(profiles,low,low+2*Q(error),early,late,drops,at)
            results = {}
            for drop in plan["drops_V"]:
                extrema = stats[Q(drop)]
                current = {}
                for floor in plan["bus_floors_V"]:
                    label = classify(extrema["infimum_V"],extrema["infimum_attained"],extrema["supremum_V"],Q(floor))
                    before = old["arms"][floor][drop]["class"]
                    check(before == "unresolved" or label == before, "preserve certified parent labels")
                    current[floor] = {"label":label,"parent_label":before}
                results[drop] = {**extrema,"floors_V":current}
            outputs[error] = {"eligible_knots":points,"eligible_open_spans":spans,"drops_V":results}
        rows.append({k:row[k] for k in ("model","ambient_C","rate_C")} | {"by_bias_V":outputs})
    check(len(rows) == 12, "complete twelve-string cohort")
    return {"study":plan["version"],"freeze_sha256":pin,"cases":rows,"summary":summarize(rows,plan)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("freeze","capture","replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE/"protocol.json")
    bound = bind(plan)
    freeze = HERE/"freeze.json"
    manifest = {"study":plan["version"],"before_first_headroom_results":True,
                "files_sha256":{file:digest(HERE/file) for file in FILES}}

    def record(path, value):
        bytes_ = (json.dumps(value,default=str,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
        if args.action == "replay":
            check(bytes_ == path.read_bytes(),f"exact replay {path.name}")
        else:
            with path.open("xb") as stream:
                stream.write(bytes_)

    if args.action == "freeze":
        record(freeze,manifest)
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    check(digest(freeze) == pin and read(freeze) == manifest,"external pin and unchanged headroom method")
    results = HERE/"results"
    if args.action == "capture":
        results.mkdir()
    record(results/"first-attempt.json",{"exclusive":True,"freeze_sha256":pin})
    report = analyze(plan,bound,pin)
    record(results/"study.json",report)
    print(json.dumps({"status":"PASS","cases":len(report["cases"]),"study_sha256":digest(results/"study.json")}))


if __name__ == "__main__":
    main()
