"""Audit through independent records and pairwise resistance bounds."""

import argparse
from bisect import bisect_left
import csv
from fractions import Fraction as Q
from itertools import accumulate, combinations, pairwise

from run_envelope import admit, bind, encode, parent, recorded, require


def literal_profiles(old, manifest):
    traces = {}
    declarations = {int(step): Q(rate) for rate, step in old["step_by_ampere"].items()}
    for spec in manifest["files"]:
        name = spec["filename"]
        cell = name.removeprefix("LGM50_cell").removesuffix(".csv")
        measurements = {rate: [] for rate in declarations.values()}
        with (parent.SOURCE / "source" / name).open(newline="") as stream:
            for _ in range(13):
                next(stream)
            for row in csv.DictReader(stream):
                step = int(row["Step"])
                if step in declarations:
                    require(row["Md"] == "D", "literal discharge mode")
                    measurements[declarations[step]].append(tuple(Q(row[k]) for k in (
                        "Test Time [s]", "Current [A]", "Voltage [V]")))
        traces[cell] = {}
        for rate, points in measurements.items():
            increments = [(b[0] - a[0]) * (b[1] + a[1]) / 7200 for a, b in pairwise(points)]
            require(increments and all(x > 0 for x in increments), "strict literal charge clock")
            traces[cell][rate] = tuple(accumulate(increments, initial=Q(0))), tuple(x[2] for x in points)
    return traces


def at(trace, q):
    axis, v = trace
    i = bisect_left(axis, q)
    if axis[i] == q:
        return v[i]
    a, b = axis[i - 1], axis[i]
    return ((b - q) * v[i - 1] + (q - a) * v[i]) / (b - a)


def slope_bounds(details, widths, epsilon):
    lows = [x - w * epsilon for x, w in zip(details, widths, strict=True)]
    highs = [x + w * epsilon for x, w in zip(details, widths, strict=True)]
    return max(0, *lows), min(highs)


def allowance_fraction(slopes, widths, grid, limit):
    admitted = Q(0)
    endpoint_bounds = [slope_bounds(s, widths, limit) for s in slopes]
    for (q0, q1), (left, right), ((a, b), (c, d)) in zip(
            pairwise(grid), pairwise(slopes), pairwise(endpoint_bounds), strict=True):
        if a <= b and c <= d:
            admitted += q1 - q0
            continue
        lower = list(zip(left, right, widths, strict=True)) + [(Q(0), Q(0), Q(0))]
        upper = list(zip(left, right, widths, strict=True))
        low, high = Q(0), Q(1)
        for x, y, w in lower:
            for u, v, z in upper:
                p, r = u - x + (w + z) * limit, v - y + (w + z) * limit
                if p < 0 and r < 0:
                    high = low
                    break
                if p < 0:
                    low = max(low, -p / (r - p))
                elif r < 0:
                    high = min(high, p / (p - r))
            if low >= high:
                break
        admitted += (q1 - q0) * max(0, high - low)
    return 1 - admitted / grid[-1]


def audit_case(traces, rates, end_aligned, retained, tolerances):
    mirrored = []
    for axis, volts in traces:
        if end_aligned:
            mirrored.append((tuple(axis[-1] - q for q in reversed(axis)), volts[::-1]))
        else:
            mirrored.append((axis, volts))
    span = min(axis[-1] for axis, _ in mirrored)
    grid = sorted({q for axis, _ in mirrored for q in axis if q <= span} | {span})
    pairs = [(i, j, rates[j] - rates[i]) for i, j in combinations(range(len(rates)), 2)]
    widths = [Q(2) / gap for _, _, gap in pairs]
    voltages = [[at(t, q) for t in mirrored] for q in grid]
    slopes = [[(v[i] - v[j]) / gap for i, j, gap in pairs] for v in voltages]
    epsilon = Q(retained["variable_R_minimum_error_V"])
    corridors = [slope_bounds(s, widths, epsilon) for s in slopes]
    require(all(low <= high for low, high in corridors), "variable upper certificate at every knot")
    bound = retained["variable_R_binding"]
    vertex = grid.index(Q(bound["depth_Ah"]))
    low, high = corridors[vertex]
    require((epsilon == 0 or low == high) and [low, high] == list(map(Q, bound["effective_R_range_ohm"]))
            and voltages[vertex] == list(map(Q, bound["voltage_V"])), "literal minimal pointwise certificate")
    fixed = Q(retained["constant_R_minimum_error_V"])
    full = [slope_bounds(s, widths, fixed) for s in slopes]
    lower, upper = max(v[0] for v in full), min(v[1] for v in full)
    require(lower <= upper and (fixed == 0 or lower == upper)
            and [lower, upper] == list(map(Q, retained["constant_R_range_ohm"])), "joint minimum nonnegative resistance")
    require(Q(retained["common_Ah"]) == span and retained["knots"] == len(grid), "all matched support and knots")
    for label in tolerances:
        value = allowance_fraction(slopes, widths, grid, Q(label))
        require(value == Q(retained["fraction_requiring_larger_error"][label]), "independent continuous resistance domains")
    return len(grid)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    plan, old, source, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    result = recorded(marker, args.study_sha256)
    require(result["study"] == marker["study"] and result["freeze_sha256"] == marker["freeze_sha256"], "same study")
    literal = literal_profiles(old, source[0])
    rates = list(map(Q, result["nominal_rates_A"]))
    require(rates == sorted(map(Q, old["step_by_ampere"])) and len(rates) == 4, "nominal rate roles")
    traced = {(r["cell"], Q(r["current_A"])): r for r in result["source_traces"]}
    for cell, groups in literal.items():
        for rate, (axis, _) in groups.items():
            saved = traced[cell, rate]
            require(axis[-1] == Q(saved["Ah"]) and len(axis) - 1 == saved["intervals"], "literal exact passed charge")
    knots = sum(audit_case([groups[q] for q in rates], rates, direction == "end", result["cells"][cell][direction],
                           plan["diagnostic_tolerances_V"])
                for cell, groups in literal.items() for direction in ("start", "end"))
    report = {"status": "PASS", "study_sha256": args.study_sha256, "discharge_profiles_checked": len(traced),
              "discharge_intervals_checked": sum(x["intervals"] for x in traced.values()),
              "merged_charge_knots_checked": knots, "pointwise_bounds_checked": 6, "constant_bounds_checked": 6,
              "continuous_tolerance_lengths_checked": 12}
    print(encode(report).decode(), end="")


if __name__ == "__main__":
    main()
