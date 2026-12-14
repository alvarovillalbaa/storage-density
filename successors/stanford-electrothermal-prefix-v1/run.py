"""Seal, capture and replay the Stanford electrothermal prefix study."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import pairwise, product
import json
from pathlib import Path

from kernel import solve_trace


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
FREEZE = HERE / "freeze.json"
ATTEMPT = HERE / "results/first-attempt.json"
STUDY = HERE / "results/study.json"
METHOD = ("README.md", "protocol.json", "kernel.py", "run.py", "audit.py", "tests/test_prefix.py")
TRACE_FIELDS = ("workbook", "step_s", "voltage_v", "current_a", "surface_c")


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes(), parse_float=Q)


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def claim(path, value):
    with path.open("xb") as stream:
        stream.write(encode(value))


def check_files(pins):
    for name, pin in pins.items():
        need(digest(OWNER / name) == pin, f"input pin {name}")


def bindings(plan):
    receipt_path = plan["power_owner_receipt"]
    receipt_pin = plan["power_owner_receipt_sha256"]
    check_files({receipt_path: receipt_pin})
    receipt = read(OWNER / receipt_path)
    need(receipt["status"] == "PASS", "parent result status")
    pins = receipt["files_sha256"] | {receipt_path: receipt_pin,
                                     plan["source_freeze"]: receipt["source"]["source_freeze_sha256"]}
    check_files(pins)
    for file in (plan["source_freeze"], plan["power_freeze"]):
        card = Path(file)
        pins.update({str(card.parent / name): pin for name, pin in read(OWNER / card)["files_sha256"].items()})
    check_files(pins)
    return pins


def frozen(plan):
    return {"study": plan["study"], "before_first_joint_surface_result": True,
            "files_sha256": {name: digest(HERE / name) for name in METHOD}, "owner_inputs_sha256": bindings(plan)}


def verify(plan, freeze_pin):
    need(digest(FREEZE) == freeze_pin, "freeze pin")
    need(read(FREEZE) == frozen(plan), "sealed method and inputs")


def read_traces(plan):
    source = (OWNER / plan["source_freeze"]).parent
    spec = read(source / "protocol.json")
    identities = {f"{model}_k{cell}_{rate}C_{temp:02d}degC.xlsx": (model, cell, temp, rate)
                  for model, cell, temp, rate in product(spec["models"], spec["cells"], spec["ambient_c"], spec["label_rates_c"])}
    traces = defaultdict(list)
    minimum_offset = min(map(Q, plan["voltage_offsets_V"]))
    with gzip.open(source / "step5.csv.gz", "rt", encoding="ascii", newline="") as stream:
        rows = csv.DictReader(stream)
        need(tuple(rows.fieldnames) == TRACE_FIELDS, "source columns")
        for row in rows:
            name = row["workbook"]
            t, v, i, surface = (Q(row[field]) for field in TRACE_FIELDS[1:])
            need(name in identities and t >= 0 and v + minimum_offset > 0 and i < 0, "valid source sample")
            traces[name].append((t, v, -i, surface))
    need(set(traces) == set(identities), "complete trace roster")
    counts = {"traces": len(traces), "physical_cells": len({(m, c) for m, c, _, _ in identities.values()}),
              "samples": sum(map(len, traces.values()))}
    need(counts == plan["expected_observations"], "frozen observation denominator")
    for name, trace in traces.items():
        model, _, _, rate = identities[name]
        gaps = [b[0] - a[0] for a, b in pairwise(trace)]
        need(gaps and 0 < min(gaps) <= max(gaps) <= spec["maximum_check_gap_s"], f"valid time intervals {name}")
        mean_current = sum(dt * (a[2]+b[2])/2 for dt, (a, b) in zip(gaps, pairwise(trace), strict=True)) / sum(gaps)
        target = rate * spec["models"][model]["nominal_ah"]
        need(abs(mean_current / target - 1) <= spec["maximum_mean_current_deviation_fraction"], f"recorded rate {name}")
    return traces, identities, spec


def summarize(plan, records, identities):
    groups = defaultdict(lambda: defaultdict(list))
    for name, (model, cell, temp, _) in identities.items():
        groups[temp, model][cell].append(records[name])
    summary = {}
    scale = plan["display_units_per_second_or_Wh_per_kg"]
    for (temp, model), member in sorted(groups.items()):
        need(len(member) == 6 and all(len(runs) == 2 for runs in member.values()), "six specimens with both original rates")
        group = {}
        for floor in map(str, plan["power_floors_W_per_kg"]):
            group[floor] = {}
            for budget in map(str, plan["surface_rise_budgets_K"]):
                arms = []
                for arm in range(3):
                    bounds = [[max(tr["roles"][floor][budget][arm]["duration"][i] for tr in runs) for i in (0, 1)]
                              for runs in member.values()]
                    arms.append({
                        "all_six_duration": [min(row[i] for row in bounds) for i in (0, 1)],
                        "dwell_counts": {
                            str(d): [sum(row[i] >= scale*d for row in bounds) for i in (0, 1)]
                            for d in plan["report_service_durations_s"]
                        },
                    })
                group[floor][budget] = arms
        summary.setdefault(str(temp), {})[model] = group
    return summary


def solve(plan, pin):
    traces, identities, spec = read_traces(plan)
    records = {name: solve_trace(trace, spec["models"][identities[name][0]]["listed_mass_kg"], plan)
               for name, trace in sorted(traces.items())}
    return {"study": plan["study"], "freeze_sha256": pin, "counts": plan["expected_observations"],
            "display_scale": plan["display_units_per_second_or_Wh_per_kg"],
            "arm_order": ["adverse", "nominal", "favorable"], "traces": records,
            "summary": summarize(plan, records, identities)}


def first_attempt(plan, pin):
    return {"study": plan["study"], "freeze_sha256": pin, "state": "exclusive_first_capture"}


def replay_input(plan, freeze_pin, study_pin):
    verify(plan, freeze_pin)
    need(ATTEMPT.read_bytes() == encode(first_attempt(plan, freeze_pin)), "first attempt")
    need(digest(STUDY) == study_pin, "study pin")
    return read(STUDY)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    if args.action == "seal":
        need(not ATTEMPT.exists() and not STUDY.exists(), "study version already attempted")
        claim(FREEZE, frozen(plan))
        print(digest(FREEZE))
    elif args.action == "capture":
        verify(plan, args.freeze_sha256)
        need(not STUDY.exists(), "study version already captured")
        ATTEMPT.parent.mkdir(exist_ok=True)
        claim(ATTEMPT, first_attempt(plan, args.freeze_sha256))
        claim(STUDY, solve(plan, args.freeze_sha256))
        print(digest(STUDY))
    else:
        replay_input(plan, args.freeze_sha256, args.study_sha256)
        need(STUDY.read_bytes() == encode(solve(plan, args.freeze_sha256)), "byte-identical replay")
        print(args.study_sha256)


if __name__ == "__main__":
    main()
