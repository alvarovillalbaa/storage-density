"""Independently integrate reconstructed power by Simpson's rule."""

from collections import Counter
import csv
import gzip
from itertools import groupby, permutations, product
import json
import math
from pathlib import Path
from statistics import median
import sys


HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE / "protocol.json").read_text())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def simpson(left, right, fraction=1.0):
    t0, v0, i0 = left
    t1, v1, i1 = right
    mid_v = v0 + (v1 - v0) * fraction / 2
    mid_i = i0 + (i1 - i0) * fraction / 2
    end_v = v0 + (v1 - v0) * fraction
    end_i = i0 + (i1 - i0) * fraction
    return (t1 - t0) * fraction * (v0 * i0 + 4 * mid_v * mid_i + end_v * end_i) / 21600


def numeric_reference(points, cutoff):
    first = points[0][0]
    hit = next((index for index, point in enumerate(points) if point[1] <= cutoff), None)
    if hit == 0:
        return "at_start", 0.0, 0.0, 0.0, 0.0
    if hit is None:
        wh = math.fsum(simpson(a, b) for a, b in zip(points, points[1:]))
        return "right_censored", points[-1][0] - first, wh, wh, None
    before = math.fsum(simpson(a, b) for a, b in zip(points[:hit - 1], points[1:hit]))
    left, right = points[hit - 1], points[hit]
    fraction = (cutoff - left[1]) / (right[1] - left[1])
    return (
        "bracketed", math.fsum((left[0], -first, fraction * (right[0] - left[0]))),
        before + simpson(left, right, fraction), before, before + simpson(left, right),
    )


def check_report(report):
    cutoff_values = PROTOCOL["cutoffs_v"]
    tolerance_wh = PROTOCOL["independent_energy_agreement_wh"]
    by_trace = {(row["workbook"], row["cutoff_v"]): row for row in report["rows"]}
    require(len(by_trace) == len(report["rows"]), "Duplicate workbook/cutoff rows")
    reference = []
    counts = Counter()
    max_energy_error = max_time_error = 0.0
    checked = set()
    with gzip.open(HERE / "step5.csv.gz", "rt", encoding="ascii", newline="") as stream:
        for workbook, records in groupby(csv.DictReader(stream), key=lambda row: row["workbook"]):
            points = [
                (float(r["step_s"]), float(r["voltage_v"]), -float(r["current_a"]))
                for r in records
            ]
            model, cell, rate, ambient = workbook.removesuffix("degC.xlsx").split("_")
            cell, rate, ambient = int(cell[1:]), int(rate[:-1]), int(ambient)
            spec = PROTOCOL["models"][model]
            durations = [b[0] - a[0] for a, b in zip(points, points[1:])]
            gap = max(durations)
            mean_current = math.fsum(
                h * (a[2] + b[2]) / 2 for h, a, b in zip(durations, points, points[1:])
            ) / math.fsum(durations)
            counts["workbooks"] += 1
            counts["samples"] += len(points)
            for cutoff in cutoff_values:
                key = (workbook, cutoff)
                require(key not in checked, f"Noncontiguous extract for {workbook}")
                checked.add(key)
                expected_mode, time, wh, left, right = numeric_reference(points, cutoff)
                row = by_trace[key]
                require(row["status"] == expected_mode, f"Status disagreement for {key}")
                require(row["samples"] == len(points), f"Sample count disagreement for {key}")
                max_time_error = max(max_time_error, abs(time - row["stop_or_last_s_from_first_sample"]))
                for field, value in (
                    ("energy_wh", wh), ("energy_lower_wh", left), ("energy_upper_wh", right)
                ):
                    if value is None:
                        require(row[field] is None, f"Unexpected upper bound for {key}")
                    else:
                        max_energy_error = max(max_energy_error, abs(value - row[field]))
                require(
                    (model, cell, rate, ambient)
                    == (row["model"], row["cell"], row["label_rate_c"], row["ambient_c"]),
                    f"Workbook identity disagreement for {key}",
                )
                require(abs(mean_current - row["mean_discharge_current_a"]) < 1e-10
                        and gap == row["max_gap_s"], f"Measurement check disagreement for {key}")
                expected_current = rate * spec["nominal_ah"]
                eligible = (
                    right is not None and gap <= PROTOCOL["maximum_check_gap_s"]
                    and abs(mean_current - expected_current)
                    <= expected_current * PROTOCOL["maximum_mean_current_deviation_fraction"]
                )
                require(eligible == row["valid_for_ranking"], f"Eligibility disagreement for {key}")
                counts[expected_mode] += 1
                for field, divisor in (
                    ("energy_wh_per_listed_kg", spec["listed_mass_kg"]),
                    ("energy_wh_per_nominal_ah", spec["nominal_ah"]),
                ):
                    require(abs(row[field] * divisor - wh) <= tolerance_wh, f"Scaling error for {key}")
                reference.append((ambient, rate, cutoff, model, eligible, wh, left, right))
    require(checked == set(by_trace), "Extra output rows")
    require(all(report[k] == counts[k] for k in ("workbooks", "samples")), "Total count disagreement")
    require(max_energy_error <= tolerance_wh, "Energy disagreement")
    require(max_time_error <= PROTOCOL["independent_time_agreement_s"], "Time disagreement")

    comparisons = {(g["ambient_c"], g["label_rate_c"], g["cutoff_v"]): g for g in report["comparisons"]}
    expected_groups = set(product(PROTOCOL["ambient_c"], PROTOCOL["label_rates_c"], cutoff_values))
    require(set(comparisons) == expected_groups, "Comparison grid disagreement")
    for key in expected_groups:
        ranges = {}
        group = comparisons[key]
        for model, spec in PROTOCOL["models"].items():
            records = [
                (wh, lower, upper)
                for *condition, candidate, eligible, wh, lower, upper in reference
                if tuple(condition) == key and candidate == model and eligible
            ]
            if len(records) == len(PROTOCOL["cells"]):
                wh, lower, upper = zip(*records)
                mass = spec["listed_mass_kg"]
                ranges[model] = (median(wh) / mass, min(lower) / mass, max(upper) / mass)
                require(all(abs(group["models"][model][field] - expected) <= tolerance_wh / mass
                            for field, expected in zip(
                                ("median_wh_per_kg", "bracket_min_wh_per_kg", "bracket_max_wh_per_kg"),
                                ranges[model],
                            )), f"Group energy disagreement for {key} {model}")
        require(set(group["models"]) == set(ranges), f"Group completeness disagreement for {key}")
        complete = len(ranges) == len(PROTOCOL["models"])
        expected_order = sorted(ranges, key=lambda m: -ranges[m][0]) if complete else None
        robust_pairs = {
            (winner, loser) for winner, loser in permutations(ranges, 2)
            if ranges[winner][1] > ranges[loser][2]
        } if complete else set()
        require(group["median_order"] == expected_order, f"Median order disagreement for {key}")
        require(robust_pairs == set(map(tuple, group["robust_pairs"])), f"Pair disagreement for {key}")
    return {
        "checked_rows": len(checked), "checked_groups": len(expected_groups), "counts": dict(counts),
        "max_energy_difference_wh": max_energy_error, "max_time_difference_s": max_time_error,
    }


if __name__ == "__main__":
    with Path(sys.argv[1]).open() as report_file:
        print(json.dumps(check_report(json.load(report_file)), indent=2, sort_keys=True))
