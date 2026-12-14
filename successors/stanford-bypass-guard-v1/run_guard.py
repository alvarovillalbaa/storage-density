"""Freeze and replay the guarded series bypass comparison."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

from guard import envelope, first_jump_ceiling

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
BYPASS = HERE.with_name("stanford-series-bypass-v1")
RECEIPT = OWNER/"docs/results/2026/11-26/stanford-series-bypass-verification.json"
FROZEN = ("README.md", "protocol.json", "guard.py", "run_guard.py", "audit_guard.py", "tests/test_guard.py")


def require(test, label):
    if not test:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def bind(plan):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned bypass receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and receipt["source"]["dataset_doi"] == plan["dataset_doi"], "same archive")
    for name, pin in receipt["files_sha256"].items():
        require(digest(OWNER/name) == pin, f"unchanged bypass result {name}")
    for name, pin in load(BYPASS/"freeze.json")["files_sha256"].items():
        require(digest(BYPASS/name) == pin, f"unchanged bypass source {name}")
    sys.path.insert(0, str(BYPASS))
    try:
        import study as bypass
        binder = bypass.bind(load(BYPASS/"protocol.json"))
    finally:
        sys.path.pop(0)
    return bypass, binder, load(BYPASS/"results/study.json")


def crossing(cells, threshold):
    ends = {k: c.crossing(threshold)[1] for k, c in cells.items()}
    require(None not in ends.values(), "all guarded cutoff events within source support")
    return ends


def case(cells, model, record, plan):
    from bypass import service, stages
    from voltage_profile import Profile

    cutoff = Q(plan["cell_floor_V"])
    require(all(min(c.profile.volts) > 0 for c in cells.values()), "positive observed cell voltage")
    late = crossing(cells, cutoff)
    late_shapes = [stages(cells, late, Profile, enabled) for enabled in (False, True)]
    result = {}
    for error in plan["error_halfwidths_V"]:
        e = Q(error)
        early = crossing(cells, cutoff+2*e) if e else late
        early_shapes = [stages(cells, early, Profile, b) for b in (False, True)] if e else late_shapes
        require(all(early[k] <= end for k, end in late.items()), "ordered cutoff events")
        ceiling = first_jump_ceiling(cells, early, late)
        arms = {}
        for floor, drop in product(plan["bus_floors_V"], plan["bypass_drops_V"]):
            f, d = Q(floor), Q(drop)
            fixed_early, fixed_late = [service(cells, s[0], f, Q(0)) for s in (early_shapes, late_shapes)]
            bypass_early, bypass_late = [service(cells, s[1], f, d) for s in (early_shapes, late_shapes)]
            value = envelope(cells, fixed_early, fixed_late, bypass_early, bypass_late, f, d, ceiling-d)
            if not e:
                expected = Q(record["bus_floors_V"][floor]["bypass_drop_V"][drop]["incremental_work_Wh"])
                require(value["paired_gain_Wh"] == [expected, expected], "exact no-error bypass parity")
            if (error, floor, drop) == ("0.025", "12", "0.10"):
                witnesses = []
                for parity in (0, 1):
                    ends = {k: early[k] if int(k)%2 == parity else late[k] for k in cells}
                    fixed, bypass = [service(cells, stages(cells, ends, Profile, b), f, d if b else Q(0))
                                     for b in (False, True)]
                    gain = bypass["net_work_Wh"] - fixed["net_work_Wh"]
                    lo, hi = value["paired_gain_Wh"]
                    require(lo <= gain <= hi, "alternating bias witness within paired gain interval")
                    witnesses.append(gain)
                value["alternating_bias_gain_Wh"] = witnesses
            arms.setdefault(floor,{})[drop] = value
        result[error] = {"early_cutoff_Ah": early, "latest_cutoff_Ah": late, "arms": arms}
    return {"model": model, "ambient_C": record["ambient_C"], "rate_C": record["rate_C"], "by_error_V": result}


def summarize(cases, plan):
    result = {}
    for error, floor, drop in product(plan["error_halfwidths_V"],plan["bus_floors_V"],plan["bypass_drops_V"]):
        arms = [row["by_error_V"][error]["arms"][floor][drop] for row in cases]
        bounds = [r["paired_gain_Wh"] for r in arms]
        value = {
            "counts": Counter(r["class"] for r in arms),
            "mean_gain_bounds_Wh": [sum(v)/len(v) for v in zip(*bounds)],
            "highest_first_bypass_voltage_ceiling_V": max(r["first_post_bypass_voltage_ceiling_V"] for r in arms)
        }
        result.setdefault(error,{}).setdefault(floor,{})[drop] = value
    return result


def analyze(plan, bound, pin):
    _, (series, parent, _), baseline = bound
    prior, original, _ = parent.bind(load(series.PARENT/"protocol.json"))
    profiles, _ = parent.profiles(prior, original)
    cohort = [r for r in baseline["cases"] if Q(r["cell_floor_V"]) == Q(plan["cell_floor_V"])]
    cases = []
    for row in cohort:
        label = row["model"]
        cells = {name: profiles[model,name][row["ambient_C"],row["rate_C"]]
                 for model,name in sorted(profiles) if model == label}
        require(set(cells) == set(range(1,7)), "all six registered cells")
        cases.append(case(cells, label, row, plan))
    require(len(cases) == 12, "all registered model/temperature/rate cases")
    return {"study": plan["version"], "freeze_sha256": pin, "cases": cases, "summary": summarize(cases,plan)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE/"protocol.json")
    bound = bind(plan)
    freeze = HERE/"freeze.json"
    manifest = {"study": plan["version"], "frozen_before_guard_outcomes": True,
                "files_sha256": {name: digest(HERE/name) for name in FROZEN}}

    def record(path, value):
        data = (json.dumps(value, default=str, sort_keys=True, separators=(",",":"), allow_nan=False)+"\n").encode()
        if args.operation == "replay":
            require(path.read_bytes() == data, f"exact replay {path.name}")
        else:
            with path.open("xb") as stream:
                stream.write(data)

    if args.operation == "freeze":
        record(freeze,manifest)
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(pin == digest(freeze) and load(freeze) == manifest, "external pin and unchanged guard study")
    results = HERE/"results"
    if args.operation == "capture":
        results.mkdir()
    record(results/"first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    report = analyze(plan,bound,pin)
    record(results/"study.json", report)
    print(json.dumps({"status":"PASS","cases":len(report["cases"]),"study_sha256":digest(results/"study.json")}))


if __name__ == "__main__":
    main()
