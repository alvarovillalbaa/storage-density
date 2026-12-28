"""Rebuild paired fits and temperatures using a separate floating method."""

from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
from math import expm1, fsum
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.with_name("stanford-discharge-energy-v1") / "step5.csv.gz"


def ok(condition, label):
    if not condition:
        raise ValueError(label)


def sample(times, values, t):
    k = bisect_right(times, t)
    if k == len(times):
        ok(t == times[-1], "no extrapolation")
        return values[-1]
    if times[k - 1] == t:
        return values[k - 1]
    w = (times[k] - t) / (times[k] - times[k - 1])
    return values[k - 1] * w + values[k] * (1 - w)


def design(initial, ambient, t, tau):
    if tau is None:
        return initial, t
    lost = -expm1(-t / tau)
    return initial + lost * (ambient - initial), tau * lost


def fit_absolute_t(raw, ambient, grid, interval):
    times = [r[0] - raw[0][0] for r in raw]
    temps = [r[1] for r in raw]
    ts = list(range(interval, int(times[-1]) + 1, interval))
    y = [sample(times, temps, t) for t in ts]
    best = None
    for tau in grid:
        baseline, response = zip(*(design(temps[0], ambient, t, tau) for t in ts), strict=True)
        gain = max(0.0, fsum(u * (b - a) for a, b, u in zip(baseline, y, response, strict=True))
                   / fsum(u * u for u in response))
        objective = fsum((a + gain * u - b) ** 2 for a, b, u in zip(baseline, y, response, strict=True))
        if best is None or objective < best[0]:
            best = objective, tau, gain
    return (*best, len(ts))


def main():
    plan = json.loads((HERE / "protocol.json").read_bytes())
    result = json.loads((HERE / "results/study.json").read_bytes())
    ok(sha256(SOURCE.read_bytes()).hexdigest() == plan["projection_sha256"], "same source tape")
    raw = defaultdict(list)
    with gzip.open(SOURCE, "rt", newline="", encoding="ascii") as stream:
        for row in csv.DictReader(stream):
            a, cell, rate, temperature = row["workbook"].removesuffix(".xlsx").split("_")
            key = a, int(cell[1:]), int(temperature.removesuffix("degC")), int(rate.removesuffix("C"))
            raw[key].append((float(row["step_s"]), float(row["surface_c"]), abs(float(row["current_a"]))))
    ok(len(raw) == result["source_traces"] == 72
       and sum(map(len, raw.values())) == result["source_samples"] == 154170, "raw projection coverage")
    cards = {(row["model"], row["cell"], row["ambient_C"]): row for row in result["fits"]}
    rows = {(r["model"], r["cell"], r["ambient_C"], r["elapsed_s"]): r for r in result["rows"]}
    roles = list(product(plan["models"], plan["cell_indices"], plan["ambient_C"]))
    ok(len(cards) == len(result["fits"]) == len(roles) and len(rows) == len(result["rows"]), "unique captured roles")
    grouped = defaultdict(lambda: defaultdict(list))
    worst = 0.0
    predictions = 0
    for model, cell, ambient in roles:
        key = model, cell, ambient
        low, high = (raw[(*key, rate)] for rate in (1, 3))
        raw_obj, tau, gain, train_count = fit_absolute_t(low, ambient, plan["tau_s"], plan["calibration_step_s"])
        card = cards[key]
        ratio = high[0][2] / low[0][2]
        ok(tau == card["tau_s"] and train_count == card["calibration_targets"], "independent optimal grid candidate")
        ok(abs(raw_obj - float(card["calibration_sse_K2"])) < 2e-8 and
           abs(gain - float(card["source_K_per_s"])) < 1e-11 and
           abs(ratio - float(card["first_current_ratio"])) < 1e-12, "independent calibration and issue current")
        ok(abs(low[0][1] - card["origin_1C_nK"] / 1e9) < 2e-8
           and abs(high[0][1] - card["origin_3C_nK"] / 1e9) < 2e-8, "paired anchors")
        times = [r[0] - high[0][0] for r in high]
        temps = [r[1] for r in high]
        for t in plan["score_s"]:
            row = rows[(*key, t)]
            observed = sample(times, temps, t)
            base, x = design(temps[0], ambient, t, tau)
            y = gain * x
            wanted = {
                "constant_source": base + y, "linear_nominal": base + 3 * y, "square_nominal": base + 9 * y,
                "linear_measured": base + ratio * y, "square_measured": base + ratio * ratio * y, "persistence": temps[0],
            }
            captured = row["forecasts_nK"]
            ok(set(captured) == set(wanted), "registered forecast arms")
            errors = [abs(captured[name] / 1e9 - value) for name, value in wanted.items()]
            worst = max(worst, abs(observed - row["observed_nK"] / 1e9), *errors)
            predictions += len(wanted)
            for group in ("pooled", f"{model}/{ambient}"):
                grouped[group][str(t)].append({k: v - row["observed_nK"] for k, v in captured.items()})
    ok(worst < 2e-8 and len(rows) == len(roles) * len(plan["score_s"]), "all sample and forecast positions")
    primary = {}
    checked = 0
    for name, table in grouped.items():
        for t, errors in table.items():
            entry = result["scores"][name][t]
            n = len(errors)
            sums, signed = Counter(), Counter()
            pair = Counter()
            for row in errors:
                for arm, value in row.items():
                    sums[arm] += abs(value)
                    signed[arm] += value
                left, right = abs(row["square_nominal"]), abs(row["linear_nominal"])
                pair["wins" if left < right else "losses" if left > right else "ties"] += 1
            ok(entry["cells"] == n and entry["square_vs_linear_nominal"] ==
               {k: pair[k] for k in ("wins", "losses", "ties")}, "paired cases")
            for a, view in entry["arms"].items():
                ok(Fraction(view["MAE_K"]) == Fraction(sums[a], n * 10**9)
                   and Fraction(view["bias_K"]) == Fraction(signed[a], n * 10**9), "exact group scores")
                checked += 1
            if int(t) == plan["primary_s"]:
                primary[name] = Fraction(sums["square_nominal"] - sums["linear_nominal"], n * 10**9)
    ok(result["primary"] == {
        "time_s": plan["primary_s"], "square_minus_linear_MAE_K": {k: str(v) for k, v in primary.items()},
        "criterion_met": all(v < 0 for k, v in primary.items() if k != "pooled"),
    }, "primary criterion")
    print(json.dumps({"status": "PASS", "independently_refit_pairs": len(cards),
                      "independent_predictions": predictions, "exact_metric_groups": checked,
                      "maximum_temperature_difference_K": worst}))


if __name__ == "__main__":
    main()
