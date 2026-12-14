"""Compare early-measurement energy forecasts at two LG M50 chamber settings."""

import argparse
import csv
from fractions import Fraction as Q
import gzip
from itertools import pairwise, product
from pathlib import Path
from statistics import mean, median
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREFIX = HERE.with_name("m50-prefix-lab-transfer-v1")
sys.path.insert(0, str(PREFIX))
import run_prefix_transfer as parent
from run_prefix_transfer import claim, contacts, digest, encode, load, require

METHOD = ("README.md", "protocol.json", "run_cold_prefix.py", "audit_cold_prefix.py", "tests/test_cold_prefix.py")
RECEIPT = OWNER / "docs/results/2026/11-28/m50-prefix-lab-transfer-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "exact earlier prefix transfer receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and all(digest(OWNER / path) == pin
            for path, pin in receipt["files_sha256"].items()), "earlier captured study and methods")
    inputs, earlier_freeze = parent.bind()
    earlier_marker = parent.admit(earlier_freeze, receipt["freeze_sha256"])
    prior = parent.recorded(earlier_marker, receipt["study_sha256"])
    old_plan, stanford, _, current, _, _ = inputs
    levels = [Q(x) for x in plan["anchors_V"] + plan["cutoffs_V"]]
    require(all(a > b > 0 for a, b in pairwise(levels)) and len(levels) == 8
            and tuple(map(Q, plan["mean_discharge_current_A"])) == current
            and old_plan["matched"]["label_rate_c"] == 1
            and plan["target_temperatures_C"] == [5, 25]
            and plan["primary_cutoff_V"] in plan["cutoffs_V"], "registered descending contact levels and current band")
    roster = {}
    _, _, measured = parent.lab.stanford(old_plan)
    for row in measured["rows"]:
        if row["model"] == "NMC" and row["label_rate_c"] == 1 and row["cutoff_v"] == 3.2:
            key = row["ambient_c"], row["cell"]
            require(key not in roster and row["valid_for_ranking"], "unique admitted 1C source role")
            roster[key] = row
    require(set(roster) == set(product(plan["target_temperatures_C"], plan["target_ids"]))
            and len({row["workbook"] for row in roster.values()}) == len(roster), "exact warm and cold Stanford roster")
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": receipt["study_sha256"], "files_sha256": {p: digest(HERE / p) for p in METHOD}}
    return (plan, inputs, stanford, roster, current, levels, prior), freeze


def traces(bound):
    _, (old_plan, stanford, reference, _, _, _), _, roster, _, _, _ = bound
    labels = {row["workbook"]: (temp, cell) for (temp, cell), row in roster.items()}
    warm = parent.read_sources(old_plan, stanford, reference)
    records = {(f"stanford_{temp}C", str(cell)): [] for temp, cell in labels.values()}
    with gzip.open(stanford["ROOT"] / stanford["TRACE_NAME"], "rt", encoding="ascii", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        require(tuple(next(rows)) == stanford["TRACE_FIELDS"], "Stanford trace extract columns")
        for name, t, v, i, _ in rows:
            if name in labels:
                temp, cell = labels[name]
                records[f"stanford_{temp}C", str(cell)].append((Q(t), Q(v), -Q(i)))
    for (temp, cell), row in roster.items():
        data = records[f"stanford_{temp}C", str(cell)]
        require(len(data) == row["samples"] and all(b[0] - a[0] <= Q("2.1") for a, b in pairwise(data)),
                "full accepted Stanford sample support")
        if temp == 25:
            require(data == warm["stanford"][row["workbook"]], "same warm trace as prefix study")
    records.update({("chen_25C", cell): data for cell, data in warm["chen"].items()})
    return records


def forecast(donors, anchor, cutoff, prefix):
    values = []
    for donor in donors:
        tail = donor[cutoff]["work_Wh"]
        if tail is None:
            return None
        if anchor is None:
            values.append(tail)
            continue
        pivot = donor[anchor]["work_Wh"]
        if prefix is None or pivot is None:
            return None
        low, point, high = (max(0, tail[0] - pivot[2]), tail[1] - pivot[1], tail[2] - pivot[0])
        require(0 <= low <= point <= high, "nonnegative remaining donor work")
        values.append((prefix[0] + low, prefix[1] + point, prefix[2] + high))
    return tuple(map(median, zip(*values, strict=True)))


def gain_bounds(baseline, translated, actual):
    if baseline is None or translated is None or actual is None:
        return None

    def distance(y, bracket):
        low, _, high = bracket
        return max(0, low - y, y - high), max(abs(y - low), abs(y - high))

    lo, _, hi = actual
    points = {lo, hi}
    for left, _, right in (baseline, translated):
        points.update(x for x in (left, (left + right) / 2, right) if lo < x < hi)
    losses = [(distance(y, baseline), distance(y, translated)) for y in points]
    return min(a - d for (a, _), (_, d) in losses), max(b - c for (_, b), (c, _) in losses)


def compare(plan, observations):
    rows = []
    for temp, cell, cutoff, reference in product(plan["target_temperatures_C"], plan["target_ids"],
                                                  plan["cutoffs_V"], plan["references"]):
        target = observations[f"stanford_{temp}C"][str(cell)]["stops"]
        donor_group = f"stanford_{temp}C" if reference == "stanford_same_temperature" else reference
        used = sorted(key for key in observations[donor_group] if donor_group == "chen_25C" or key != str(cell))
        donors = [observations[donor_group][key]["stops"] for key in used]
        actual = target[cutoff]["work_Wh"]
        baseline = forecast(donors, None, cutoff, None)
        forecasts = {"absolute": {"prediction_Wh": baseline,
                                  "error_Wh": None if baseline is None or actual is None else baseline[1] - actual[1]}}
        for anchor in plan["anchors_V"]:
            prefix = target[anchor]["work_Wh"]
            translated = forecast(donors, anchor, cutoff, prefix)
            forecasts[anchor] = {
                "prediction_Wh": translated,
                "error_Wh": None if translated is None or actual is None else translated[1] - actual[1],
                "gain_interval_Wh": gain_bounds(baseline, translated, actual),
                "measured_fraction": None if prefix is None or actual is None or actual[1] == 0 else prefix[1] / actual[1],
            }
        rows.append({"temperature_C": temp, "cell": cell, "cutoff_V": cutoff, "reference": reference,
                     "donor_group": donor_group, "donors": used, "observed_Wh": actual, "forecasts": forecasts})
    return rows


def summarize(plan, rows):
    summary = []
    for temp, level, group in product(plan["target_temperatures_C"], plan["cutoffs_V"], plan["references"]):
        selected = [r["forecasts"] for r in rows if (r["temperature_C"], r["cutoff_V"], r["reference"]) == (temp, level, group)]
        arms = {}
        for model in ("absolute", *plan["anchors_V"]):
            errors = [f[model]["error_Wh"] for f in selected if f[model]["error_Wh"] is not None]
            complete = len(errors) == len(selected)
            result = {"scored": len(errors), "MAE_Wh": mean(map(abs, errors)) if complete else None,
                      "max_error_Wh": max(map(abs, errors)) if complete else None,
                      "mean_signed_error_Wh": mean(errors) if complete else None}
            if model != "absolute":
                paired = [f for f in selected if f[model]["gain_interval_Wh"] is not None]
                gains = [f[model]["gain_interval_Wh"] for f in paired]
                fractions = [f[model]["measured_fraction"] for f in selected if f[model]["measured_fraction"] is not None]
                result.update({"paired": len(gains), "strict_gains": sum(abs(f["absolute"]["error_Wh"]) > abs(f[model]["error_Wh"]) for f in paired),
                               "bracket_gains": sum(lo > 0 for lo, _ in gains), "bracket_losses": sum(hi < 0 for _, hi in gains),
                               "measured_fraction_range": (min(fractions), max(fractions)) if fractions else None})
            arms[model] = result
        summary.append({"temperature_C": temp, "cutoff_V": level, "reference": group, "forecasts": arms})
    return summary


def compute(bound, marker):
    plan, _, _, roster, current, levels, prior = bound
    observations = {}
    for (group, cell), trace in traces(bound).items():
        record = contacts(trace, levels, current)
        if group.startswith("stanford_"):
            temp = int(group.removeprefix("stanford_").removesuffix("C"))
            point = record["stops"][plan["primary_cutoff_V"]]["work_Wh"]
            require(point is not None and abs(float(point[1]) - roster[temp, int(cell)]["energy_wh"]) < 1e-10,
                    "reconciled Stanford 3.2 V work")
        alias = "stanford" if group == "stanford_25C" else "chen" if group == "chen_25C" else None
        if alias:
            key = roster[25, int(cell)]["workbook"] if alias == "stanford" else cell
            earlier = prior["observations"][alias][key]
            require(all(encode(stop) == encode(earlier["stops"][level]) for level, stop in record["stops"].items()),
                    "unchanged earlier exact work bounds and contacts")
        observations.setdefault(group, {})[cell] = record
    rows = compare(plan, observations)
    return marker | {"observations": observations, "rows": rows, "summary": summarize(plan, rows)}


def admitted(freeze, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == freeze, "externally pinned unchanged cold prefix study")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(load(OUT / "first-attempt.json") == marker and digest(path) == pin, "externally pinned first outcome")
    return load(path)


def arguments(actions=False):
    parser = argparse.ArgumentParser(description=__doc__)
    if actions:
        parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256", required=not actions)
    parser.add_argument("--study-sha256", required=not actions)
    return parser.parse_args()


def main():
    args = arguments(actions=True)
    bound, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admitted(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
        claim(OUT / "study.json", compute(bound, marker))
    else:
        previous = recorded(marker, args.study_sha256)
        require(encode(previous) == encode(compute(bound, marker)), "byte-identical cold prefix replay")
    print(digest(OUT / "study.json"))


if __name__ == "__main__":
    main()
