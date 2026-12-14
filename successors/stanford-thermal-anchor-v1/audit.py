"""Independently read the source traces, check the ODE and enumerate error corners."""

from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
from math import exp, expm1
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = HERE.with_name("stanford-thermal-scaling-v1")
SOURCE = HERE.with_name("stanford-discharge-energy-v1") / "step5.csv.gz"
NANO = 10 ** 9


def check(condition, label):
    if not condition:
        raise ValueError(label)


def read(path):
    return json.loads(path.read_bytes())


def read_raw(seconds):
    expected = read(UPSTREAM / "protocol.json")["projection_sha256"]
    check(sha256(SOURCE.read_bytes()).hexdigest() == expected, "step-5 bytes match the parent protocol")
    traces = defaultdict(list)
    with gzip.open(SOURCE, "rt", newline="", encoding="ascii") as stream:
        for row in csv.DictReader(stream):
            name = row["workbook"]
            if "_3C_" in name:
                traces[name].append((Fraction(row["step_s"]), row["surface_c"]))
    samples = {}
    for name, entries in traces.items():
        times, temps = zip(*entries)
        for dt in (0, *seconds):
            target = times[0] + dt
            index = bisect_right(times, target)
            if times[index - 1] == target:
                temp = Fraction(temps[index - 1])
            else:
                weight = (target - times[index - 1]) / (times[index] - times[index - 1])
                temp = (1 - weight) * Fraction(temps[index - 1]) + weight * Fraction(temps[index])
            samples[name, dt] = round(temp * NANO)
    return samples


def recurrence(initial, anchor, ambient, anchor_s, target_s, tau):
    if tau is None:
        return anchor + max(0, (anchor - initial) * (target_s - anchor_s) / anchor_s)
    g = exp(-anchor_s / tau)
    shift = max(0, anchor - ambient - g * (initial - ambient))
    f = (target_s - anchor_s) / tau
    return ambient + exp(-f) * (anchor - ambient) + shift * expm1(-f) / expm1(-anchor_s / tau)


def error_corners(first, anchor, target, ratio, radius):
    gaps = []
    for a, b, y in product((-radius, radius), repeat=3):
        gaps.extend((target + y - (anchor + b), target + y - ratio * (anchor + b) + (ratio - 1) * (first + a)))
    if min(gaps) > 0:
        return {"direction": "above", "gap_nK": min(gaps)}
    if max(gaps) < 0:
        return {"direction": "below", "gap_nK": -max(gaps)}
    return {"direction": "inside_or_indeterminate", "gap_nK": 0}


def main():
    plan = read(HERE / "protocol.json")
    result = read(HERE / "results/study.json")
    parent = read(UPSTREAM / "results/study.json")
    origin = {(r["model"], r["cell"], r["ambient_C"]): r for r in parent["fits"]}
    baseline = {(r["model"], r["cell"], r["ambient_C"], r["elapsed_s"]): r for r in parent["rows"]}
    expected = set(product(("LFP", "NCA", "NMC"), range(1, 7), (5, 25), plan["anchors_s"], plan["targets_s"]))
    actual = {(r["model"], r["cell"], r["ambient_C"], r["anchor_s"], r["target_s"]) for r in result["rows"]}
    check(actual == expected and len(result["rows"]) == len(expected), "all matched forecast cases occur once")
    samples = read_raw(sorted(set(plan["anchors_s"] + plan["targets_s"])))
    check(len(samples) == 180, "all 36 sets of five raw temperature readings")
    grouped = defaultdict(list)
    max_error = 0
    bound_checks = 0
    for row in result["rows"]:
        model, cell, ambient = row["model"], row["cell"], row["ambient_C"]
        a, t = row["anchor_s"], row["target_s"]
        name = f"{model}_k{cell}_3C_{ambient:02d}degC.xlsx"
        first, anchor, target = (samples[name, dt] for dt in (0, a, t))
        check((first, anchor, target) == (row["origin_nK"], row["anchor_nK"], row["observed_nK"]), "exact raw interpolation")
        tau = origin[model, cell, ambient]["tau_s"]
        check(row["tau_s"] == tau, "cooling parameter inherited only from paired 1C")
        registered = row["forecast_nK"]
        for arm, fixed_tau in (("anchored", tau), ("anchored_no_exchange", None)):
            val = recurrence(first / NANO, anchor / NANO, ambient, a, t, fixed_tau)
            max_error = max(max_error, abs(registered[arm] / NANO - val))
        check(registered["anchor_persistence"] == anchor and
              registered["inherited_quadratic"] == baseline[model, cell, ambient, t]["forecasts_nK"]["square_nominal"],
              "both forecast comparisons share the registered pairing")
        ratio, remainder = divmod(t, a)
        expected_bounds = {}
        if not remainder:
            for error in plan["independent_sample_error_K"]:
                expected_bounds[error] = error_corners(first, anchor, target, ratio, int(Fraction(error) * NANO))
                bound_checks += 1
        check(row["exclusion"] == expected_bounds, "all extreme temperature corners give the same bound")
        grouped[f"{a}/{t}", f"{model}/{ambient}"].append(row)
        grouped[f"{a}/{t}", "pooled"].append(row)

    check(max_error <= 1e-9, "independent recurrence agrees within one nanokelvin")
    summary_keys = {(w, g) for w, groups in result["summaries"].items() for g in groups}
    check(summary_keys == grouped.keys(), "all windows and groups are summarized")
    primary = f'{plan["primary_anchor_s"]}/{plan["primary_target_s"]}'
    expected_primary = {}
    for (window, group), rows in grouped.items():
        stats = result["summaries"][window][group]
        check(stats["pairs"] == len(rows), "summary sample count")
        for name, metrics in stats["scores"].items():
            deltas = [Fraction(r["forecast_nK"][name] - r["observed_nK"], NANO) for r in rows]
            check(Fraction(metrics["MAE_K"]) == sum(map(abs, deltas)) / len(rows) and
                  Fraction(metrics["bias_K"]) == sum(deltas) / len(rows), "exact score reconstruction")
        for radius, recorded in stats["exclusion"].items():
            check(recorded == Counter(r["exclusion"][radius]["direction"] for r in rows), "excluded direction counts")
        if window == primary:
            errors = {arm: sum(abs(r["forecast_nK"][arm] - r["observed_nK"]) for r in rows) for arm in rows[0]["forecast_nK"]}
            expected_primary[group] = errors["anchored"] < min(errors["anchor_persistence"], errors["inherited_quadratic"])
    overall = all(win for group, win in expected_primary.items() if group != "pooled")
    check(result["primary"] == {"window_s": primary, "wins_both": expected_primary, "criterion_met": overall},
          "primary registered comparison")
    print(json.dumps({"status": "PASS", "source_readings": len(samples), "forecast_rows": len(actual),
                      "forecasts": len(actual) * 4, "independent_corner_bounds": bound_checks,
                      "summary_groups": len(grouped), "max_forecast_difference_K": max_error}))


if __name__ == "__main__":
    main()
