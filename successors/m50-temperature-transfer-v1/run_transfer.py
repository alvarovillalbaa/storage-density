"""Score thermal voltage interpolation with entire-cell coefficient holdouts."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("m50-temperature-voltage-envelope-v1.0.1")
sys.path.insert(0, str(PARENT))
import run_corrected as parent
from run_temperature import claim, digest, encode, load, require, thermal_profiles
from temperature import COVARIATES, fit

FILES = ("README.md", "protocol.json", "run_transfer.py", "audit_transfer.py")
RECEIPT = OWNER / "docs/results/2026/11-28/m50-temperature-voltage-envelope-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned temperature envelope receipt")
    receipt = load(RECEIPT)
    hashes = receipt["files_sha256"]
    require(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in hashes.items()),
            "exact source receipt and files")
    inherited, old, source, previous, parent_freeze = parent.bind()
    relative = PARENT.relative_to(OWNER).as_posix()
    marker = parent.admit(parent_freeze, hashes[f"{relative}/freeze.json"])
    result = parent.recorded(marker, hashes[f"{relative}/results/study.json"])
    rates = tuple(map(Q, result["nominal_rates_A"]))
    require(rates == tuple(map(Q, (plan["anchor_rates_A"][0], *plan["query_rates_A"], plan["anchor_rates_A"][1])))
            and tuple(plan["channels"]) == COVARIATES and plan["alignments"] == ["start", "end"]
            and Q(plan["cutoff_V"]) == Q(inherited["cutoff_V"])
            and Q(plan["beta_limit_V_per_K"]) == Q(inherited["diagnostic_coefficient_limit_V_per_K"])
            and Q(plan["diagnostic_voltage_target_V"]) == Q(inherited["target_error_V"]),
            "same measured charge supports, currents, temperature channels and diagnostic thresholds")
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": hashes[f"{relative}/results/study.json"],
              "files_sha256": {path: digest(HERE / path) for path in FILES}}
    return (plan, old, source, previous, result, rates), freeze


def observations(inputs):
    plan, old, source, previous, result, rates = inputs
    traces, crossing = thermal_profiles(old, source, previous, Q(plan["cutoff_V"]))
    require(sorted(traces) == plan["expected_cells"] and encode(crossing) == encode(result["first_3V_contacts_Ah"]),
            "same cells and first 3 V contacts")
    for alignment in plan["alignments"]:
        cells = {}
        for cell, traces_by_rate in traces.items():
            ordered = [traces_by_rate[r] for r in rates]
            points = parent.points(ordered, list(crossing[cell].values()), alignment == "end", True)
            card = result["results"][alignment]["until_3V"]["per_cell"][cell]
            require(len(points) == card["knots"] and [points[0][0], points[-1][0]] == list(map(Q, card["coordinate_bounds_Ah"])),
                    "exact inherited common charge grid")
            if alignment == "end":
                points.reverse()
            cells[cell] = points
        yield alignment, cells


def predictors(points, rates, channel):
    queries = {}
    for idx, current in enumerate(rates[1:-1], 1):
        weight = (current - rates[0]) / (rates[-1] - rates[0])
        rows = []
        for charge, voltage, cell, chamber in points:
            signal = cell if channel == COVARIATES[0] else tuple(a - b for a, b in zip(cell, chamber, strict=True))
            voltage_gap = voltage[idx] - (1 - weight) * voltage[0] - weight * voltage[-1]
            temperature_gap = signal[idx] - (1 - weight) * signal[0] - weight * signal[-1]
            rows.append((charge, voltage_gap, temperature_gap))
        queries[current] = rows
    return queries


def fitted(groups, box, target):
    lines = {Q(0): Q(0)}
    for queries in groups:
        for rows in queries.values():
            for _, bias, temperature in rows:
                for slope, intercept in ((-temperature, bias), (temperature, -bias)):
                    if slope not in lines or intercept > lines[slope]:
                        lines[slope] = intercept
    return fit(lines, box, target)["bounded"]


def score(rows, beta, target):
    errors = [(q, bias - beta * t) for q, bias, t in rows]
    maximum, peak_charge = max((abs(value), q) for q, value in errors)
    work = peak_work = Q(0)
    for (left, e1), (right, e2) in pairwise(errors):
        width = abs(right - left)
        if e1 * e2 < 0:
            at_crossing = work + width * e1 * e1 / (2 * (e1 - e2))
            peak_work = max(peak_work, abs(at_crossing))
        work += width * (e1 + e2) / 2
        peak_work = max(peak_work, abs(work))
    return {"max_abs_voltage_error_V": maximum, "peak_coordinate_Ah": peak_charge,
            "signed_terminal_work_error_Wh": work, "max_abs_cumulative_work_error_Wh": peak_work,
            "meets_voltage_target": maximum <= target}


def calculate(inputs, marker):
    plan, *_, rates = inputs
    box, target = Q(plan["beta_limit_V_per_K"]), Q(plan["diagnostic_voltage_target_V"])
    results = {}
    for alignment, cells in observations(inputs):
        results[alignment] = {}
        for channel in COVARIATES:
            matrix = {cell: predictors(points, rates, channel) for cell, points in cells.items()}
            folds = {}
            for test in sorted(matrix):
                donors = [k for k in sorted(matrix) if k != test]
                training = fitted([matrix[k] for k in donors], box, target)
                oracle = fitted([matrix[test]], box, target)
                values = {"zero": Q(0), "donor": training["beta_V_per_K"], "oracle": oracle["beta_V_per_K"]}
                checks = {arm: {str(i): score(rows, beta, target) for i, rows in matrix[test].items()}
                          for arm, beta in values.items()}
                worst = {arm: max(r["max_abs_voltage_error_V"] for r in rows.values()) for arm, rows in checks.items()}
                points = cells[test]
                folds[test] = {"training_cells": donors, "knots": len(points),
                               "ordered_charge_endpoints_Ah": [points[0][0], points[-1][0]],
                               "coefficient_V_per_K": values, "training_max_abs_voltage_error_V": training["residual_V"],
                               "max_abs_voltage_error_V": worst, "query_scores": checks}
            results[alignment][channel] = folds
    primary = results["start"][COVARIATES[0]]
    return marker | {"results": results, "primary_improvements": sum(
        row["max_abs_voltage_error_V"]["donor"] < row["max_abs_voltage_error_V"]["zero"] for row in primary.values()),
                     "primary_met": all(row["max_abs_voltage_error_V"]["donor"] < row["max_abs_voltage_error_V"]["zero"]
                                        for row in primary.values())}


def admit(freeze, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == freeze, "externally pinned transfer method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(load(OUT / "first-attempt.json") == marker and digest(path) == pin, "externally pinned transfer result")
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
        claim(OUT / "study.json", calculate(inputs, marker))
    else:
        saved = recorded(marker, args.study_sha256)
        require(encode(saved) == encode(calculate(inputs, marker)), "byte-identical transfer replay")
    print(digest(OUT / "study.json"))


if __name__ == "__main__":
    main()
