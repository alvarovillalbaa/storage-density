"""Seal, calculate and replay the fixed-dwell Stanford frontiers."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

from frontier import at_budget, caps, compare, prefix


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-electrothermal-prefix-v1")
RECEIPT = OWNER / "docs/results/2026/11-27/stanford-electrothermal-prefix-verification.json"
METHOD = ("README.md", "protocol.json", "frontier.py", "run_frontier.py",
          "audit_frontier.py", "tests/test_frontier.py")

sys.path.insert(0, str(PARENT))
import run as prior
from run import check_files, claim, digest, encode, need, read
sys.path.pop(0)


def bind(plan):
    need(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned EN-02 producer receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS", "verified EN-02 producer")
    check_files(receipt["files_sha256"])
    parent_plan = read(PARENT / "protocol.json")
    prior.verify(parent_plan, receipt["freeze_sha256"])
    need(plan["duration_s"] == parent_plan["report_service_durations_s"]
         and plan["comparisons_W_per_kg"] == parent_plan["power_floors_W_per_kg"]
         and plan["comparisons_K"] == parent_plan["surface_rise_budgets_K"],
         "same parent comparison anchors")
    return parent_plan


def manifest(plan):
    return {"study": plan["study"], "before_first_frontier": True,
            "parent_receipt_sha256": plan["parent_receipt_sha256"],
            "files_sha256": {name: digest(HERE / name) for name in METHOD}}


def check_freeze(plan, pin):
    file = HERE / "freeze.json"
    need(digest(file) == pin and read(file) == manifest(plan), "external pin and exact method")


def inputs(parent):
    traces, ids, source = prior.read_traces(parent)
    e = 2 * Q(parent["independent_surface_reading_error_bound_K"])
    arms = dict(zip(("adverse", "nominal", "favorable"),
                    zip(map(Q, parent["voltage_offsets_V"]), (e, Q(0), -e), strict=True), strict=True))
    return traces, ids, source, arms


def build(plan, parent, pin):
    traces, ids, source, arms = inputs(parent)
    floors, budgets = plan["comparisons_W_per_kg"], plan["comparisons_K"]
    durations = plan["duration_s"]
    rates = source["label_rates_c"]
    cutoff = Q(parent["cutoff_V"])
    parent_scores = read(PARENT / "results/study.json")
    per_trace, groups = {}, defaultdict(lambda: defaultdict(dict))
    for name, (cell_model, specimen, ambient, rate) in ids.items():
        mass = source["models"][cell_model]["listed_mass_kg"]
        per_trace[name] = {}
        for duration in durations:
            per_trace[name][str(duration)] = result = {}
            for arm, (offset, shift) in arms.items():
                extrema = prefix(traces[name], mass, duration, offset, shift)
                rectangle = caps(extrema, duration, cutoff)
                result[arm] = {"extrema": extrema, "region": rectangle}
                groups[(ambient, cell_model, duration, arm)][specimen][rate] = rectangle

    comparisons, controls = {}, {"anchors": 0, "inside_parent_enclosures": 0, "discrepancies": []}
    for (ambient, cell_model, duration, arm), specimens in sorted(groups.items()):
        options = list(specimens.values())
        need(len(options) == 6 and all(set(x) == set(rates) for x in options), "complete paired cohort")
        result = compare(rates, options, floors, budgets)
        comparisons.setdefault(str(ambient), {}).setdefault(cell_model, {}).setdefault(str(duration), {})[arm] = result
        counts = {}
        for budget in budgets:
            by_cell = [at_budget([r for r in opts.values() if r is not None], budget) for opts in options]
            counts[str(budget)] = {}
            for floor in floors:
                count = sum(p is not None and (p.value > floor or (p.value == floor and p.closed)) for p in by_cell)
                counts[str(budget)][str(floor)] = count
                role = list(arms).index(arm)
                lo, hi = parent_scores["summary"][str(ambient)][cell_model][str(floor)][str(budget)][role]["dwell_counts"][str(duration)]
                controls["anchors"] += 1
                if lo <= count <= hi:
                    controls["inside_parent_enclosures"] += 1
                else:
                    controls["discrepancies"].append([ambient, cell_model, duration, arm, budget, floor, count, [lo, hi]])
        result["per_specimen_counts"] = counts
    return {"study": plan["study"], "freeze_sha256": pin, "power_unit": "W/kg listed cell mass",
            "time_unit": "s from first discharge sample", "temperature_unit": "K above first surface sample",
            "region_layout": ["power_ceiling", "rise_floor"], "endpoint_layout": ["value", "inclusive"],
            "counts": parent["expected_observations"], "comparisons": comparisons,
            "parent_controls": controls, "traces": per_trace}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    results = HERE / "results"
    parent = bind(plan)
    if args.action == "seal":
        need(not results.exists(), "unattempted version")
        claim(HERE / "freeze.json", manifest(plan))
        print(digest(HERE / "freeze.json"))
        return
    pin = args.freeze_sha256
    check_freeze(plan, pin)
    marker = {"study": plan["study"], "freeze_sha256": pin, "state": "exclusive_first_capture"}
    first = results / "first-attempt.json"
    study = results / "study.json"
    if args.action == "capture":
        results.mkdir()
        claim(first, marker)
        claim(study, build(plan, parent, pin))
    else:
        need(first.read_bytes() == encode(marker), "first attempt")
        need(study.read_bytes() == encode(build(plan, parent, pin)), "byte-identical study replay")
    print(json.dumps({"status": "PASS", "study_sha256": digest(study)}))


if __name__ == "__main__":
    main()
