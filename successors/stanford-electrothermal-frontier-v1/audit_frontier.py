"""Audit using clipped endpoints and a sweep of thermal thresholds."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from itertools import takewhile
import json

from run_frontier import HERE, PARENT, bind, check_freeze, digest, encode, inputs, need, read


def endpoints(trace, horizon, mass, offset, shift, cutoff):
    origin = trace[0][0]
    end = origin + horizon
    if trace[-1][0] < end:
        return {"extrema": None, "region": None}
    through = list(takewhile(lambda row: row[0] <= end, trace))
    points = [(t - origin, v + offset, i, surface - trace[0][3] + (shift if j else 0))
              for j, (t, v, i, surface) in enumerate(through)]
    if through[-1][0] < end:
        t, v, i, surface = trace[len(through)]
        next_values = v + offset, i, surface - trace[0][3] + shift
        before, *previous = points[-1]
        fraction = (horizon - before) / (t - origin - before)
        points.append((horizon, *(a * (1 - fraction) + b * fraction
                                  for a, b in zip(previous, next_values, strict=True))))
    # For positive factors, equal slope signs give a monotone product.
    # Opposite slope signs give a concave product. Both minimize at an endpoint.
    need(all(v > 0 and i > 0 for _, v, i, _ in points), "positive loaded voltage and discharge current")
    vmin = min((v, t) for t, v, _, _ in points)
    pmin = min((v * i / mass, t) for t, v, i, _ in points)
    smax = min((-s, t) for t, _, _, s in points)
    rise = -smax[0], smax[1]
    region = ((pmin[0], pmin[1] == horizon), (rise[0], rise[1] == horizon)) if (
        vmin[0] > cutoff or vmin == (cutoff, horizon)) else None
    return {"extrema": (vmin, pmin, rise), "region": region}


def power_at_rise(options, stage, horizon_rate=None):
    best = []
    for cell in options:
        candidates = []
        for rate, region in cell.items():
            if region is None or (horizon_rate is not None and rate != horizon_rate):
                continue
            power, (rise, equality_allowed) = region
            if stage is None or stage >= (rise, not equality_allowed):
                candidates.append(power)
        best.append(max(candidates, default=None))
    return min(best) if all(p is not None for p in best) else None


def sweep(options, rates, shared):
    jumps = sorted({(region[1][0], not region[1][1]) for cell in options for region in cell.values()
                    if region is not None})
    last, corners = None, []
    for budget in jumps:
        if shared:
            power = max((v for rate in rates if (v := power_at_rise(options, budget, rate)) is not None), default=None)
        else:
            power = power_at_rise(options, budget)
        if power is not None and (last is None or power > last):
            last = power
            corners.append((power, (budget[0], not budget[1])))
    return corners


def audit(plan, parent, saved):
    traces, ids, source, arms = inputs(parent)
    grouped = defaultdict(lambda: defaultdict(dict))
    checked = 0
    for key, (model, specimen, ambient, rate) in ids.items():
        mass = source["models"][model]["listed_mass_kg"]
        for duration in plan["duration_s"]:
            for arm, (offset, shift) in arms.items():
                rect = endpoints(traces[key], duration, mass, offset, shift, Q(parent["cutoff_V"]))
                need(json.loads(encode(rect)) == saved["traces"][key][str(duration)][arm],
                     f"exact independent extrema and eligibility {key} {duration} {arm}")
                grouped[ambient, model, duration, arm][specimen][rate] = rect["region"]
                checked += 1

    predecessors = read(PARENT / "results/study.json")["summary"]
    controls = 0
    rates = source["label_rates_c"]
    for (ambient, model, duration, arm), cells in grouped.items():
        options = list(cells.values())
        summary = saved["comparisons"][str(ambient)][model][str(duration)][arm]
        rate_corners = {r: sweep([{r: cell[r]} for cell in options], [r], True) for r in rates}
        by_rate = {r: values[0] if values else None for r, values in rate_corners.items()}
        need(json.loads(encode(by_rate)) == summary["shared_by_rate"], "rate-labeled intersections")
        for share, label in ((True, "one_rate"), (False, "per_specimen")):
            corners = sweep(options, rates, share)
            result = summary[label]
            need(json.loads(encode(corners)) == result["corners"], "independent thermal threshold sweep")
            for power in plan["comparisons_W_per_kg"]:
                floor = next((rise for p, rise in corners if p >= (power, True)), None)
                need(json.loads(encode(floor)) == result["rise_floor_at_W_per_kg"][str(power)],
                     "inverse surface slice")
            for budget in plan["comparisons_K"]:
                stage = (budget, False) if budget is not None else None
                scored = [power_at_rise(options, stage, rate) for rate in rates] if share else [
                    power_at_rise(options, stage)]
                ceiling = max((p for p in scored if p is not None), default=None)
                need(json.loads(encode(ceiling)) == result["power_ceiling_at_K"][str(budget)],
                     "power slice at exact surface budget")
                if share:
                    continue
                for floor in plan["comparisons_W_per_kg"]:
                    cell_maxima = [power_at_rise([cell], stage) for cell in options]
                    count = sum(p is not None and p >= (floor, True) for p in cell_maxima)
                    need(count == summary["per_specimen_counts"][str(budget)][str(floor)], "per-specimen count")
                    panel = predecessors[str(ambient)][model][str(floor)][str(budget)][list(arms).index(arm)]
                    lo, hi = panel["dwell_counts"][str(duration)]
                    controls += lo <= count <= hi
    need(controls == saved["parent_controls"]["inside_parent_enclosures"], "parent controls verified")
    return {"status": "PASS", "trace_duration_sensing_checks": checked,
            "cohort_duration_sensing_checks": len(grouped), "parent_enclosures_reproduced": controls}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    check_freeze(plan, args.freeze_sha256)
    result_path = HERE / "results/study.json"
    result = read(result_path)
    need(result["freeze_sha256"] == args.freeze_sha256, "pinned result")
    report = audit(plan, bind(plan), result)
    print(encode(report | {"study_sha256": digest(result_path)}).decode(), end="")
