"""Capture and replay the crossed-condition energy attribution."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

from attribution import dominance_range, endpoint, matched_charge, split


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-temperature-rate-v1")
RECEIPT = OWNER / "docs/results/2026/11-25/stanford-temperature-rate-verification.json"
FILES = ("README.md", "protocol.json", "attribution.py", "run.py", "audit.py", "tests/test_attribution.py")
ROLES = ("reference", "cold", "high_rate", "combined_target")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def bind(plan):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned temperature-rate receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and receipt["source"]["doi"] == plan["dataset_doi"],
            "accepted original evidence and source identity")
    for file, pin in receipt["sha256"].items():
        require(digest(OWNER / file) == pin, f"unchanged parent evidence {file}")
    for file, pin in load(PARENT / "freeze.json")["files_sha256"].items():
        require(digest(PARENT / file) == pin, f"unchanged preceding method {file}")
    spec = importlib.util.spec_from_file_location("temperature_rate_run", PARENT / "run.py")
    parent = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PARENT))
    try:
        spec.loader.exec_module(parent)
    finally:
        sys.path.pop(0)
    parent_plan = load(PARENT / "protocol.json")
    require(plan["offset_V"] == parent_plan["cutoff_offset_V"]
            and plan["cutoffs_V"] == parent_plan["cutoffs_V"], "same cutoff design")
    return parent, parent_plan, parent.bind(parent_plan)


def measure(curves, row, cutoff, radius):
    nominal = [endpoint(c, cutoff) for c in curves]
    def fraction(value):
        return None if value is None else Q(value)

    expected = [(s["status"], fraction(s["stop_Ah"]), fraction(s["energy_Wh"]))
                for s in row["source_corners"]]
    require(nominal == expected, "exact agreement with all archived nominal endpoints")
    extremes = [(endpoint(c, cutoff + radius), endpoint(c, cutoff - radius)) for c in curves]
    band = row["offset_sensitivity"].get("actual_minus_multiplicative_Wh")
    total = None if band is None else [-Q(x) for x in reversed(band)]
    terms = split(nominal)
    if terms["status"] == "complete":
        require(terms["error_Wh"] == -Q(row["scalar"]["actual_minus_multiplicative_Wh"]),
                "same multiplicative forecast as the predecessor")
    offset = dominance_range(curves, extremes)
    if offset["status"] == "bounded":
        low, high = offset["reach_to_voltage_ordering_ratio_box"]
        ratio = terms["predicted_charge_Ah"] * terms["observed_mean_V"] / (
            nominal[-1].charge_Ah * terms["predicted_mean_V"])
        require(low <= ratio <= high, "nominal inside offset box")
        offset["charge_dominance_certified"] = total is not None and total[0] > 0 and low > 1
        offset["charge_dominance_excluded"] = high <= 1 or (total is not None and total[1] <= 0)
    return {"model": row["model"], "cell": row["cell"], "attribution": terms,
            "offset_attribution": offset, "energy_error_Wh_box": total,
            "matched_nominal": matched_charge(curves, nominal),
            "matched_offset_common": matched_charge(curves, [pair[0] for pair in extremes])}


def mean(rows, key):
    return sum(r[key] for r in rows) / len(rows) if rows else None


def summary(rows):
    terms = [r["attribution"] for r in rows]
    scores = [r for r in terms if r["status"] == "complete"]
    over = [r for r in scores if r["error_Wh"] > 0]
    offsets = [r["offset_attribution"] for r in rows]
    matched = [r["matched_nominal"] for r in rows if r["matched_nominal"]["status"] == "complete"]
    offset_prefix = [r["matched_offset_common"] for r in rows
                     if r["matched_offset_common"]["status"] == "complete"]
    return {"cases": len(rows), "attribution_statuses": Counter(r["status"] for r in terms),
            "overpredicted_positive_stops": len(over),
            "underpredicted_positive_stops": sum(r["error_Wh"] < 0 for r in scores),
            "charge_dominant_overpredictions": sum(r["reach_dominates"] for r in over),
            "mean_reach_Wh_on_overpredictions": mean(over, "reach_Wh"),
            "mean_voltage_Wh_on_overpredictions": mean(over, "voltage_Wh"),
            "mean_voltage_contribution_opposes_overprediction": sum(r["voltage_Wh"] < 0 for r in over),
            "offset_statuses": Counter(r["status"] for r in offsets),
            "offset_average_bounds": Counter(m for r in offsets for m in r.get("voltage_bound_methods", [])),
            "offset_charge_dominance_certified": sum(r.get("charge_dominance_certified", False) for r in offsets),
            "offset_charge_dominance_excluded": sum(r.get("charge_dominance_excluded", False) for r in offsets),
            "offset_charge_dominance_indeterminate": sum(r["status"] == "bounded" and not
                (r["charge_dominance_certified"] or r["charge_dominance_excluded"]) for r in offsets),
            "matched_nominal_measurable": len(matched),
            "matched_nominal_mean_error_V": mean(matched, "predicted_minus_observed_V"),
            "matched_nominal_overpredictions": sum(r["predicted_minus_observed_V"] > 0 for r in matched),
            "matched_offset_common_measurable": len(offset_prefix),
            "matched_offset_common_overpredictions": sum(r["predicted_minus_observed_V"] > 0 for r in offset_prefix)}


def study(plan, pin, parent, parent_plan, inputs):
    prior, original, _ = inputs
    profiles, _ = parent.profiles(prior, original)
    roles = [tuple(parent_plan["roles"][role]) for role in ROLES]
    archived = load(PARENT / "results/study.json")["cutoffs_V"]
    cutoffs = {}
    for label, group in archived.items():
        identities = [(row["model"], row["cell"]) for row in group["rows"]]
        require(len(identities) == len(profiles) == 18 and set(identities) == set(profiles), "same 18 cells")
        rows = [measure([profiles[cell][role] for role in roles], row, Q(label), Q(plan["offset_V"]))
                for cell, row in zip(identities, group["rows"], strict=True)]
        details = {m: summary([r for r in rows if r["model"] == m]) for m in ("LFP", "NCA", "NMC")}
        cutoffs[label] = {"summary": {"all": summary(rows), **details}, "rows": rows}
    primary = cutoffs[plan["primary_cutoff_V"]]["summary"]["all"]
    return {"version": plan["version"], "status": "PASS", "freeze_sha256": pin, "cutoffs_V": cutoffs,
            "source_counts": {"cells": len(profiles), "traces": 72, "samples": original["samples"],
                              "reconciled_nominal_endpoints": sum(len(b["rows"]) * 4 for b in cutoffs.values())},
            "primary_majority_met": 2 * primary["charge_dominant_overpredictions"] > primary["overpredicted_positive_stops"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE / "protocol.json")
    parents = bind(plan)
    freeze = HERE / "freeze.json"
    baseline = {"version": plan["version"], "frozen_before_attribution_scores": True,
                "files_sha256": {k: digest(HERE / k) for k in FILES}}
    if args.action == "freeze":
        with freeze.open("xb") as writer:
            writer.write(encoded(baseline))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == baseline, "external pin and unchanged attribution protocol")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()

    def keep(name, data):
        path = out / name
        if args.action == "capture":
            with path.open("xb") as writer:
                writer.write(encoded(data))
        else:
            require(path.read_bytes() == encoded(data), f"byte-identical replay {name}")

    keep("first-attempt.json", {"freeze_sha256": pin, "exclusive": True})
    result = study(plan, pin, *parents)
    keep("study.json", result)
    print(json.dumps({"status": result["status"], "source_counts": result["source_counts"],
                      "study_sha256": digest(out / "study.json")}))


if __name__ == "__main__":
    main()
