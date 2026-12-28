"""Capture and replay the crossed-temperature and rate comparison."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

from curves import Chord, PROFILE_KERNEL, SumCurve, compare


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / "stanford-matched-charge-v1"
RECEIPT = OWNER / "docs/results/2026/11-25/stanford-matched-charge-verification.json"
FROZEN = ("README.md", "protocol.json", "curves.py", "run.py", "tests/test_curves.py")
PREDICTORS = ("additive", "multiplicative", "voltage_curve")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def load(p):
    return json.loads(p.read_bytes())


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def bind(plan):
    require(digest(RECEIPT) == plan["matched_charge_receipt_sha256"], "pinned matched-charge receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS", "accepted prior evidence")
    for name, pin in receipt["artifacts_sha256"].items():
        require(digest(OWNER / name) == pin, f"unchanged preceding evidence {name}")
    for name, pin in load(PARENT / "freeze.json")["files_sha256"].items():
        require(digest(PARENT / name) == pin, f"unchanged preceding method {name}")
    freeze = PROFILE_KERNEL / "freeze.json"
    require(digest(freeze) == plan["profile_kernel_freeze_sha256"]
            and digest(PROFILE_KERNEL / "voltage_profile.py") == load(freeze)["files_sha256"]["voltage_profile.py"],
            "pinned exact charge-linear profile kernel")
    spec = importlib.util.spec_from_file_location("matched_charge_run", PARENT / "run.py")
    prior = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PARENT))
    try:
        spec.loader.exec_module(prior)
    finally:
        sys.path.pop(0)
    original, design = prior.bind(load(PARENT / "protocol.json"))
    require(plan["dataset_doi"] == original["source_doi"], "same source release")
    return prior, original, design


def profiles(prior, original):
    raw = prior.read_traces()
    q_profiles, refs = defaultdict(dict), defaultdict(list)
    for row in original["rows"]:
        refs[row["workbook"]].append(row)
    require(len(raw) == 72 and set(raw) == set(refs) and sum(map(len, raw.values())) == original["samples"],
            "complete observed projection")
    interpolation_difference = Q(0)
    for name, points in raw.items():
        trace = prior.reconstruct(points)
        knots = [trace.prefix_at(i)[0] for i in range(len(points))]
        chord = Chord.make(knots, [Q(v, prior.SCALE) for _, v, _ in points])
        cell, role = prior.key(refs[name][0])[:2], prior.key(refs[name][0])[2:]
        require(role not in q_profiles[cell], "unique measurement corner")
        q_profiles[cell][role] = chord
        for r in refs[name]:
            h = Q(str(r["cutoff_v"]))
            time_linear = trace.stop(prior.ticks(str(r["cutoff_v"])))
            status, q = chord.crossing(h)
            mapped = {"initial_at_or_below": "at_start", "crossed": "bracketed", "right_censored": "right_censored"}
            require(r["valid_for_ranking"] and len(points) == r["samples"] and mapped[status] == r["status"]
                    and time_linear is not None and abs(time_linear[1] - Q(str(r["energy_wh"]))) < Q("1e-10"),
                    "original time-linear energy and exact crossing status")
            interpolation_difference = max(interpolation_difference, abs(chord.work(q) - time_linear[1]))
    require(len(q_profiles) == 18 and all(len(x) == 4 for x in q_profiles.values()), "full crossed design")
    return q_profiles, interpolation_difference


def describe(rows):
    result = {}
    for name in ("all", "LFP", "NCA", "NMC"):
        cells = [r for r in rows if name == "all" or r["model"] == name]
        paired = [r for r in cells if all(x is not None for x in r["absolute_errors_Wh"].values())]
        residuals = {}
        for key in ("actual_minus_additive_raw_Wh", "actual_minus_multiplicative_Wh"):
            bands = [r["offset_sensitivity"].get(key) for r in cells]
            nominal = [r["scalar"].get(key) for r in cells]
            residuals[key] = {
                "nominal_negative": sum(q is not None and q < 0 for q in nominal),
                "nominal_positive": sum(q is not None and q > 0 for q in nominal),
                "negative_under_offsets": sum(q is not None and q[1] < 0 for q in bands),
                "positive_under_offsets": sum(q is not None and q[0] > 0 for q in bands),
                "crosses_or_touches_zero_under_offsets": sum(q is not None and q[0] <= 0 <= q[1] for q in bands),
                "unbounded_or_undefined": bands.count(None)
            }
        curve = [r["voltage_curve"] for r in cells if "signed_Wh" in r["voltage_curve"]]
        result[name] = {
            "cases": len(cells), "complete_all_arm_pairs": len(paired),
            "MAE_Wh_common_cases": {k: sum(r["absolute_errors_Wh"][k] for r in paired) / len(paired)
                                    if paired else None for k in PREDICTORS},
            "MAE_Wh_per_arm": {k: sum(errors) / len(errors) if (errors := [
                r["absolute_errors_Wh"][k] for r in cells if r["absolute_errors_Wh"][k] is not None
            ]) else None for k in PREDICTORS},
            "scored_by_arm": {k: sum(r["absolute_errors_Wh"][k] is not None for r in cells) for k in PREDICTORS},
            "raw_additive_prediction_below_zero": sum(r["scalar"].get("additive_raw_Wh", Q(0)) < 0 for r in cells),
            "curve_reach_larger_absolute_contribution": sum(abs(r["charge_reach_Wh"]) > abs(r["common_voltage_Wh"]) for r in curve),
            "curve_signed_error_positive": sum(r["signed_Wh"] > 0 for r in curve),
            "curve_signed_error_negative": sum(r["signed_Wh"] < 0 for r in curve),
            "residuals": residuals,
        }
    return result


def study(plan, pin, prior, original, design):
    curves, delta = profiles(prior, original)
    require(set(curves) == {(m, c) for m in design["models"] for c in design["cells"]}, "same 18 cell identities")
    roles = tuple(tuple(plan["roles"][name]) for name in ("reference", "cold", "high_rate", "combined_target"))
    records = {label: [] for label in plan["cutoffs_V"]}
    for (m, c), cases in sorted(curves.items()):
        ref, cold, fast, target = (cases[k] for k in roles)
        predicted = SumCurve.make(ref, cold, fast)
        for label, rows in records.items():
            error = compare(ref, cold, fast, target, predicted, Q(label), Q(plan["cutoff_offset_V"]))
            rows.append({"model": m, "cell": c, "prediction_support_Ah": predicted.profile.charge[-1], **error})
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin,
            "source_counts": {"cells": len(curves), "traces": 72, "samples": original["samples"],
                              "reconciled_prior_cutoff_rows": len(original["rows"])},
            "max_source_reconstruction_difference_Wh": delta,
            "cutoffs_V": {label: {"rows": rows, "summary": describe(rows)} for label, rows in records.items()}}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("freeze", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    args = cli.parse_args()
    plan = load(HERE / "protocol.json")
    parents = bind(plan)
    freeze = HERE / "freeze.json"
    baseline = {"version": plan["version"], "frozen_before_joint_scores": True,
                "files_sha256": {k: digest(HERE / k) for k in FROZEN}}
    if args.action == "freeze":
        with freeze.open("xb") as writer:
            writer.write(encoded(baseline))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == baseline, "external pin and unchanged study")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()

    def keep(name, record):
        path = out / name
        value = encoded(record)
        if args.action == "capture":
            with path.open("xb") as writer:
                writer.write(value)
        else:
            require(path.read_bytes() == value, f"byte-identical scientific replay {name}")

    keep("first-attempt.json", {"freeze_sha256": pin, "exclusive": True})
    result = study(plan, pin, *parents)
    keep("study.json", result)
    print(json.dumps({"status": "PASS", "source_counts": result["source_counts"],
                      "study_sha256": digest(out / "study.json")}))


if __name__ == "__main__":
    main()
