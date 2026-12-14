"""Measure bidirectional LG M50 energy transfer after a target prefix."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
import gzip
from itertools import pairwise
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("m50-lab-transfer-v1")
sys.path.insert(0, str(PARENT))
import run as lab
from chen import HEADER, require
from run import digest, load

METHOD = ("README.md", "protocol.json", "run_prefix_transfer.py", "audit_prefix_transfer.py")
RECEIPT = OWNER / "docs/results/2026/11-25/m50-lab-transfer-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
MODELS = ("absolute", "prefix_shift", "prefix_scale")
COMPARISONS = ("cross_lab", "same_lab")
LABS = ("chen", "stanford")


def encode(doc):
    return (json.dumps(doc, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()


def claim(path, doc):
    with path.open("xb") as stream:
        stream.write(encode(doc))


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned two-lab receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and all(digest(OWNER / receipt[k]["path"]) == receipt[k]["sha256"]
                                               for k in ("freeze", "first_attempt", "result")), "immutable source study")
    parent = load(PARENT / "protocol.json")
    require(load(PARENT / "freeze.json") == lab.freeze_payload(parent)
            and load(OWNER / receipt["first_attempt"]["path"]) == {
                "freeze_sha256": receipt["freeze"]["sha256"], "exclusive": True}, "validated cohort and source bytes")
    stanford, _, _ = lab.stanford(parent)
    accepted = load(OWNER / receipt["result"]["path"])
    rates = tuple(map(Q, plan["mean_current_A"]))
    high, anchor = map(Q, plan["early_window_V"])
    cutoffs = tuple(map(Q, plan["evaluation_cutoffs_V"]))
    require(rates == tuple(Q(str(v)) for v in parent["matched"]["mean_current_a"])
            and plan["nominal_temperature_C"] == parent["matched"]["ambient_c"] == 25
            and plan["cohorts"] == {"chen": 3, "stanford": 6}
            and list(MODELS) == plan["models"] and list(COMPARISONS) == plan["comparisons"]
            and high > anchor > cutoffs[0] and all(a > b > 0 for a, b in pairwise(cutoffs)), "frozen cohort and cutoff roles")
    reference = {"stanford": {r["workbook"]: r for r in accepted["stanford"]},
                 "chen": {r["cell"]: r for r in accepted["chen"] if r["step"] == 17}}
    require({k: len(v) for k, v in reference.items()} == plan["cohorts"], "exact nine-cell matched roster")
    inputs = parent, stanford, reference, rates, (high, anchor), cutoffs
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": receipt["result"]["sha256"], "files_sha256": {p: digest(HERE / p) for p in METHOD}}
    return inputs, freeze


def read_sources(parent, stanford, reference):
    records = {"chen": {}, "stanford": defaultdict(list)}
    path = stanford["ROOT"] / stanford["TRACE_NAME"]
    with gzip.open(path, "rt", encoding="ascii", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        require(tuple(next(rows)) == stanford["TRACE_FIELDS"], "Stanford trace extract columns")
        for name, t, v, i, _ in rows:
            if name in reference["stanford"]:
                records["stanford"][name].append((Q(t), Q(v), -Q(i)))
    step = parent["chen_discharge_steps"]["17"]
    for cell in reference["chen"]:
        with (PARENT / "source" / f"LGM50_cell{cell}.csv").open(encoding="utf-8", newline="") as stream:
            for _ in range(13):
                next(stream)
            rows = csv.DictReader(stream, strict=True)
            require(rows.fieldnames == HEADER, "Chen cycler columns")
            selected = [r for r in rows if r["Step"] == "17"]
        require(all(r["Md"] == "D" and r["Cycle P"] == "0" and int(r["Cycle C"]) == step["cycle_c"] for r in selected)
                and all(int(b["Rec"]) == int(a["Rec"]) + 1 for a, b in pairwise(selected)), "matched contiguous Chen step")
        records["chen"][cell] = [tuple(Q(r[k]) for k in ("Step Time [s]", "Voltage [V]", "Current [A]")) for r in selected]
    for name, group in records.items():
        require(set(group) == set(reference[name]) and all(len(trace) == reference[name][cell]["samples"]
                                                           for cell, trace in group.items()), "all accepted source samples")
    return records


def energy(seconds, v0, i0, v1, i1):
    return seconds * (2 * v0 * i0 + v0 * i1 + v1 * i0 + 2 * v1 * i1) / 21600


def contacts(trace, levels, rate_band):
    origin = trace[0][0]
    done = {}
    remaining = set(levels)
    for level in levels:
        if trace[0][1] <= level:
            done[str(level)] = {"status": "at_start", "seconds": Q(0), "work_Wh": (Q(0), Q(0), Q(0))}
            remaining.remove(level)
    work = charge = Q(0)
    require(all(t >= 0 and v > 0 and i > 0 for t, v, i in trace), "valid discharge sign and coordinates")
    for (t0, v0, i0), (t1, v1, i1) in pairwise(trace):
        h = t1 - t0
        require(h > 0, "increasing source clock")
        charge += h * (i0 + i1) / 2
        next_work = work + energy(h, v0, i0, v1, i1)
        for level in sorted(remaining):
            if v1 <= level:
                fraction = (v0 - level) / (v0 - v1)
                stop = work + energy(h * fraction, v0, i0, level, i0 + fraction * (i1 - i0))
                done[str(level)] = {"status": "bracketed", "seconds": t0 - origin + h * fraction,
                                    "work_Wh": (work, stop, next_work)}
                remaining.remove(level)
        work = next_work
    end = trace[-1][0] - origin
    mean = charge / end
    require(rate_band[0] <= mean <= rate_band[1], "all discharges match the registered current range")
    for level in remaining:
        done[str(level)] = {"status": "right_censored", "seconds": end, "work_Wh": None}
    return {"samples": len(trace), "mean_current_A": mean, "stops": done}


def prefix_prediction(target, donors, levels, cutoff):
    upper, anchor = map(str, levels)
    target0, target1 = (target[level]["work_Wh"] for level in (upper, anchor))
    output = {key: [] for key in MODELS}
    for rows in donors:
        start, pivot, end = (rows[k]["work_Wh"] for k in (upper, anchor, cutoff))
        if end is None:
            continue
        output["absolute"].append(end)
        if target1 is None or pivot is None:
            continue
        tail = (max(0, end[0] - pivot[2]), end[1] - pivot[1], end[2] - pivot[0])
        output["prefix_shift"].append(tuple(a + b for a, b in zip(target1, tail, strict=True)))
        if target0 is None or start is None or pivot[0] <= start[2] or target1[0] <= target0[2]:
            continue
        factors = ((target1[0] - target0[2]) / (pivot[2] - start[0]),
                   (target1[1] - target0[1]) / (pivot[1] - start[1]),
                   (target1[2] - target0[0]) / (pivot[0] - start[2]))
        output["prefix_scale"].append(tuple(a + b * c for a, b, c in zip(target1, tail, factors, strict=True)))
    return {k: tuple(map(median, zip(*values, strict=True))) if len(values) == len(donors) else None
            for k, values in output.items()}


def errors(prediction, observation):
    if prediction is None or observation is None:
        return {"predicted_work_Wh": prediction, "signed_error_Wh": None, "absolute_error_bounds_Wh": None}
    a, b, c = prediction
    x, y, z = observation
    lo, hi = a - z, c - x
    return {"predicted_work_Wh": prediction, "signed_error_Wh": b - y,
            "absolute_error_bounds_Wh": (max(Q(0), lo, -hi), max(abs(lo), abs(hi)))}


def compare(records, window, cutoffs):
    results = []
    for target_lab in LABS:
        for cell in sorted(records[target_lab]):
            target = records[target_lab][cell]["stops"]
            prefix = {str(k): target[str(k)] for k in window}
            for mode, donor_lab in zip(COMPARISONS, (next(lab for lab in LABS if lab != target_lab), target_lab), strict=True):
                used = sorted(set(records[donor_lab]) - ({cell} if mode == "same_lab" else set()))
                donors = [records[donor_lab][name]["stops"] for name in used]
                for level in map(str, cutoffs):
                    observed = target[level]["work_Wh"]
                    prediction = prefix_prediction(prefix, donors, window, level)
                    results.append({"target_lab": target_lab, "cell": cell, "donor_lab": donor_lab, "donors": used,
                                    "comparison": mode, "cutoff_V": level, "observed_work_Wh": observed,
                                    "models": {k: errors(prediction[k], observed) for k in MODELS}})
    return results


def summarize(rows, cutoffs):
    summary = {}
    for mode in COMPARISONS:
        summary[mode] = {}
        for name in LABS:
            tiers = [r for r in rows if r["comparison"] == mode and r["target_lab"] == name]
            summary[mode][name] = {}
            for level in map(str, cutoffs):
                selected = [r["models"] for r in tiers if r["cutoff_V"] == level]
                result = {}
                for k in MODELS:
                    valid = [r[k] for r in selected if r[k]["signed_error_Wh"] is not None]
                    signed = [Q(r["signed_error_Wh"]) for r in valid]
                    complete = len(valid) == len(selected)
                    paired = [(r["absolute"], r[k]) for r in selected if r["absolute"]["signed_error_Wh"] is not None
                              and r[k]["signed_error_Wh"] is not None]
                    result[k] = {"scored": len(valid), "mean_abs_error_Wh": sum(map(abs, signed)) / len(signed) if complete else None,
                                 "mean_signed_error_Wh": sum(signed) / len(signed) if complete else None,
                                 "smaller_error_than_absolute": sum(abs(Q(a["signed_error_Wh"])) > abs(Q(b["signed_error_Wh"]))
                                                                    for a, b in paired),
                                 "smaller_under_sampling_brackets": sum(Q(a["absolute_error_bounds_Wh"][0]) >
                                                                         Q(b["absolute_error_bounds_Wh"][1]) for a, b in paired)}
                summary[mode][name][level] = result
    return summary


def compute(inputs, marker):
    parent, stanford, reference, rate, window, cutoffs = inputs
    raw = read_sources(parent, stanford, reference)
    stops = {name: {cell: contacts(trace, window + cutoffs, rate) for cell, trace in group.items()}
             for name, group in raw.items()}
    for lab, group in stops.items():
        for cell, card in group.items():
            for cutoff in (Q(3), Q(16, 5)):
                at = card["stops"][str(cutoff)]
                prior = reference[lab][cell]["stops"][str(float(cutoff))]
                require(at["status"] == prior["status"] and abs(float(at["work_Wh"][1]) - prior["energy_wh"]) < 1e-10,
                        "reconciles earlier lab comparison")
    rows = compare(stops, window, cutoffs)
    return marker | {"early_window_V": window, "evaluation_cutoffs_V": cutoffs, "observations": stops,
                     "rows": rows, "summary": summarize(rows, cutoffs)}


def admit(freeze, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == freeze, "externally pinned prefix transfer study")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(load(OUT / "first-attempt.json") == marker and digest(path) == pin, "externally pinned prefix transfer outcome")
    return load(path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    inputs, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
        claim(OUT / "study.json", compute(inputs, marker))
    else:
        result = recorded(marker, args.study_sha256)
        require(encode(result) == encode(compute(inputs, marker)), "byte-identical prefix transfer replay")
    print(digest(OUT / "study.json"))


if __name__ == "__main__":
    main()
