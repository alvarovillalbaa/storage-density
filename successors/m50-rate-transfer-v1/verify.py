"""Independently reconstruct retained forecasts from the published CSV files."""

from bisect import bisect_left
import csv
from itertools import accumulate
import json
from math import fsum, isclose
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "m50-lab-transfer-v1/source"
STEPS = {"1/2": 7, "5/2": 12, "5": 17, "15/2": 22}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def agree(actual, retained):
    check(isclose(actual, float(retained), abs_tol=5.001e-7, rel_tol=0),
          f"independent numerical readback {actual}, {retained}")


def observed_curves(cell):
    with (SOURCE / f"LGM50_cell{cell}.csv").open(newline="") as stream:
        for _ in range(13):
            next(stream)
        rows = list(csv.DictReader(stream))
    traces = {}
    for rate, step in STEPS.items():
        selected = [r for r in rows if r["Step"] == str(step)]
        timed = [tuple(map(float, (r["Test Time [s]"], r["Current [A]"], r["Voltage [V]"])))
                 for r in selected]
        check(all(r["Md"] == "D" for r in selected), "mode D")
        increments = ((b[0] - a[0]) * (a[1] + b[1]) / 7200 for a, b in zip(timed, timed[1:]))
        charges = list(accumulate(increments, initial=0.0))
        traces[rate] = charges, [row[2] for row in timed]
    return traces


def evaluate(trace, q):
    x, y = trace
    j = bisect_left(x, q)
    if x[j] == q:
        return y[j]
    width = x[j] - x[j - 1]
    return ((q - x[j - 1]) * y[j] + (x[j] - q) * y[j - 1]) / width


def work(trace, stop):
    x, y = trace
    j = bisect_left(x, stop)
    if j == 0:
        return 0.0
    completed = ((x[i + 1] - x[i]) * (y[i + 1] + y[i]) * 0.5 for i in range(j - 1))
    return fsum(completed) + (stop - x[j - 1]) * (y[j - 1] + evaluate(trace, stop)) * 0.5


def first(trace, threshold):
    x, y = trace
    index = next((i for i, v in enumerate(y) if v <= threshold), None)
    if index is None:
        return "right_censored", None
    if index == 0:
        return "initial_at_or_below", 0.0
    alpha = (threshold - y[index - 1]) / (y[index] - y[index - 1])
    return "crossed", (1 - alpha) * x[index - 1] + alpha * x[index]


def domain(traces, end):
    return sorted({q for x, _ in traces for q in x if q < end} | {end})


def absolute_error(x, a, b):
    delta = [u - v for u, v in zip(a, b, strict=True)]
    work_pieces = []
    for i in range(len(x) - 1):
        left, right = delta[i:i + 2]
        width = x[i + 1] - x[i]
        if left * right < 0:
            before = width * left / (left - right)
            work_pieces.extend((abs(left) * before / 2, abs(right) * (width - before) / 2))
        else:
            work_pieces.append(width * (abs(left) + abs(right)) / 2)
    return fsum(work_pieces) / x[-1], max(map(abs, delta))


def audit():
    result = json.loads((HERE / "results/study.json").read_text())
    archive = {cell: observed_curves(cell) for cell in ("02", "03", "04")}
    for row in result["source_roles"]:
        coords, _ = archive[row["cell"]][row["current_A"]]
        check(STEPS[row["current_A"]] == row["step"] and len(coords) - 1 == row["intervals"],
              "source role identity and interval count")
        agree(coords[-1], row["Ah"])
    crossings = paired = profiles = 0
    for row in result["cases"]:
        cell, rate = row["cell"], row["query_A"]
        donors = sorted(set(archive) - {cell})
        check(donors == row["donors"], "target query excluded from training")
        anchors = [archive[c][r] for c in archive for r in ("1/2", "5")]
        admitted = anchors + [archive[c][rate] for c in donors]
        horizon = min(x[-1] for x, _ in admitted)
        agree(horizon, row["prediction_support_Ah"])
        grid = domain(admitted, horizon)
        weight = {"5/2": 4 / 9, "15/2": 14 / 9}[rate]
        rules = {
            "own_5A": [(1, cell, "5")],
            "local_affine": [(1 - weight, cell, "1/2"), (weight, cell, "5")],
            "donor_mean": [(0.5, c, rate) for c in donors],
        }
        rules["donor_corrected"] = rules["local_affine"] + rules["donor_mean"] + [
            (factor, c, anchor) for c in donors
            for factor, anchor in (((weight - 1) / 2, "1/2"), (-weight / 2, "5"))
        ]
        truth = archive[cell][rate]
        for key, weights in rules.items():
            p = grid, [fsum(w * evaluate(archive[c][r], q) for w, c, r in weights) for q in grid]
            kept = row["arms"][key]
            end = min(horizon, truth[0][-1])
            error_grid = domain([p, truth], end)
            mae, max_error = absolute_error(error_grid, [evaluate(p, q) for q in error_grid],
                                            [evaluate(truth, q) for q in error_grid])
            volt = kept["voltage"]
            agree(mae, volt["MAE_V"])
            agree(max_error, volt["max_absolute_V"])
            agree(end, volt["shared_Ah"])
            agree(work(p, end) - work(truth, end), volt["signed_common_Wh"])
            profiles += 1
            for cutoff, retained in kept["cutoffs"].items():
                v = {"16/5": 3.2, "3": 3.0}[cutoff]
                for curve, label in ((p, "predicted"), (truth, "observed")):
                    state, q = first(curve, v)
                    role = "prediction" if label == "predicted" else "observation"
                    check(state == retained[f"{role}_status"], "first-passage status")
                    if q is not None:
                        agree(q, retained[f"{label}_Ah"])
                        agree(work(curve, q), retained[f"{label}_Wh"])
                    else:
                        check(retained[f"{label}_Ah"] is retained[f"{label}_Wh"] is None, "censor retained")
                ph, oh = first(p, v)[1], first(truth, v)[1]
                if ph is not None and oh is not None:
                    end = min(ph, oh)
                    delta = work(p, ph) - work(truth, oh)
                    common = work(p, end) - work(truth, end)
                    agree(delta, retained["signed_Wh"])
                    agree(ph - oh, retained["signed_Ah"])
                    agree(common, retained["common_voltage_Wh"])
                    agree(delta - common, retained["charge_reach_Wh"])
                    check(retained["within_0_25_Wh_and_0_10_Ah"] == (abs(delta) <= 0.25 and abs(ph - oh) <= 0.10),
                          "independent joint tolerance")
                    paired += 1
                crossings += 1
    check((len(result["source_roles"]), profiles, crossings) == (12, 24, 48), "full audit coverage")
    return {"status": "PASS", "source_roles": 12, "voltage_profiles": profiles,
            "cutoff_roles": crossings, "paired_cutoff_errors": paired}


if __name__ == "__main__":
    print(json.dumps(audit()))
