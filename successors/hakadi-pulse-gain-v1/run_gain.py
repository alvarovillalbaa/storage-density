"""Fit an unbounded nonnegative pulse gain with exact shift enclosures."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PULSE = HERE.with_name("hakadi-pulse-transfer-v1")
sys.path.insert(0, str(PULSE))
import run_pulse as parent
from enclosure import Range, interp
from pulse import CHARGE, parse, static_profile, summarize
from run_pulse import claim, digest, encoded, load, prior, require

RECEIPT = OWNER / "docs/results/2026/11-28/hakadi-pulse-transfer-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_gain.py", "audit_gain.py")


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["pulse_transfer_receipt_sha256"], "pinned pulse transfer receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and
            all(digest(OWNER / p) == pin for p, pin in receipt["files_sha256"].items()),
            "unchanged pulse transfer inputs and results")
    context, upstream = parent.bind()
    pulse_plan, archives, _, _ = context
    upstream_pin = receipt["files_sha256"][str((PULSE / "freeze.json").relative_to(OWNER))]
    result = parent.recorded(parent.admit(upstream, upstream_pin), plan["pulse_study_sha256"])
    require(plan["response_windows"] == pulse_plan["pulse_response_windows"] and
            plan["pulse_charge_model"] == "recorded" and
            plan["charge_anchors_Ah"] == pulse_plan["charge_anchors_Ah"] and
            Q(plan["shared_shift_radius_Ah"]) == Q(pulse_plan["alignment_radius_Ah"]) and
            Q(plan["comparison_residual_V"]) == Q(pulse_plan["comparison_residual_V"]) and
            plan["cell_ids"] == list(archives) and plan["minimum_gain"] == 0 and plan["maximum_gain"] is None,
            "registered matched data and unbounded nonnegative gain")
    freeze = {"study": plan["study"], "pulse_receipt_sha256": plan["pulse_transfer_receipt_sha256"],
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, context, result, freeze


def affine_minimum(voltage, prediction):
    """Minimize the maximum affine contrast for nonnegative gain."""
    lines = sorted((xlow - xhigh, ylow - yhigh, i, j) if i != j else (Q(0), Q(0), i, j)
                   for i, ((ylow, _), (_, xhigh)) in enumerate(zip(voltage, prediction, strict=True))
                   for j, ((_, yhigh), (xlow, _)) in enumerate(zip(voltage, prediction, strict=True)))
    hull, starts = [], []
    for _, parallel in groupby(lines, key=lambda x: x[0]):
        slope, intercept, i, j = line = max(parallel)
        start = None
        while hull:
            m, b, _, _ = hull[-1]
            start = (b - intercept) / (slope - m)
            if len(hull) == 1 or start > starts[-1]:
                break
            hull.pop()
            starts.pop()
        hull.append(line)
        starts.append(start)
    at_zero = bisect_right(starts[1:], 0)
    for k in range(at_zero, len(hull)):
        slope, intercept, i, j = hull[k]
        if slope < 0:
            continue
        gain = Q(0) if k == at_zero else starts[k]
        if not gain or not slope:
            dual = [(i, j, Q(1))]
        else:
            m, _, a, b = hull[k - 1]
            dual = [(a, b, slope / (slope - m)), (i, j, -m / (slope - m))]
        return (intercept + gain * slope) / 2, gain, dual
    raise ValueError("zero contrast must bound the envelope from below")


def difference_grid(traces, lo, hi):
    points = {lo, hi}
    for xs, _, _ in traces:
        require(xs[0] <= lo < hi <= xs[-1], "complete shift interval inside both recorded curves")
        points.update(xs[bisect_right(xs, lo):bisect_left(xs, hi)])
    xs = sorted(points)
    (q1, v1, i1), (q2, v2, i2) = traces
    vi = [(interp(q1, v1, p) - interp(q2, v2, p), interp(q2, i2, p) - interp(q1, i1, p)) for p in xs]
    return xs, vi


def fit(grids, radius, tolerance, budget):
    def ranges(a, b):
        bounds = [(y.interval(q + a * CHARGE, q + b * CHARGE),
                   x.interval(q + a * CHARGE, q + b * CHARGE)) for q, y, x in grids]
        return tuple(zip(*bounds, strict=True))

    def point(shift):
        voltage, prediction = ranges(shift, shift)
        optimum, gain, _ = affine_minimum(voltage, prediction)
        raw = [y - gain * x for (y, _), (x, _) in zip(voltage, prediction, strict=True)]
        bias = (min(raw) + max(raw)) / 2
        require(optimum == (max(raw) - min(raw)) / 2, "attaining point maximum residual")
        return {"shift_Ah": shift, "gain": gain, "bias_V": bias, "maximum_residual_V": optimum,
                "residuals_V": [v - bias for v in raw]}

    rank = lambda p: (p["maximum_residual_V"], p["shift_Ah"], p["gain"])
    witness = min((point(s) for s in (-radius, Q(0), radius)), key=rank)
    leaves = []

    def visit(lo, hi):
        lower, gain, dual = affine_minimum(*ranges(lo, hi))
        heappush(leaves, (lower, lo, hi, gain, dual))

    visit(-radius, radius)
    for _ in range(budget):
        if witness["maximum_residual_V"] - leaves[0][0] <= tolerance:
            break
        _, a, b, _, _ = heappop(leaves)
        middle = (a + b) / 2
        for lo, hi in ((a, middle), (middle, b)):
            witness = min(witness, point((lo + hi) / 2), key=rank)
            visit(lo, hi)
    lower, upper = leaves[0][0], witness["maximum_residual_V"]
    require(0 <= lower <= upper, "certified minimax enclosure")
    return {"minimum_residual_V": [lower, upper], "witness": witness, "width_target_met": upper - lower <= tolerance,
            "shift_cover": [{"shift_Ah": [a, b], "lower_residual_V": low, "relaxed_gain": gain, "dual": dual}
                            for low, a, b, gain, dual in sorted(leaves, key=lambda item: item[1])]}


def evaluate(plan, context, previous, marker):
    pulse_plan, archives, source, roles = context
    points = prior.points(source, roles)
    traces = {}
    for role in roles:
        q, vi = static_profile(points[role["name"]])
        v, i = zip(*vi, strict=True)
        traces[role["cell"], role["label_rate_C"]] = q, v, i
    anchors = list(map(Q, plan["charge_anchors_Ah"]))
    radius = Q(plan["shared_shift_radius_Ah"])
    tolerance = Q(plan["fit_width_target_V"])
    out = {}
    for cell, payload in archives.items():
        pulses = summarize(parse(payload), pulse_plan)
        old = previous["cells"][str(cell)]
        require(encoded(pulses) == encoded(old["pulse_windows"]), "reconstructed pulse windows match pinned measurements")
        charge = [p["charge_Ah"][plan["pulse_charge_model"]] for p in pulses]
        diffs = [(q * CHARGE, difference_grid((traces[cell, 1], traces[cell, 2]),
                                             (q - radius) * CHARGE, (q + radius) * CHARGE)) for q in anchors]
        windows = {}
        for window in plan["response_windows"]:
            measured = [p["response"][window]["resistance_ohm"] for p in pulses]
            ratios = [interp(charge, measured, q) for q in anchors]
            old_arm = old["transfer"][f"{plan['pulse_charge_model']}:{window}"]
            require(encoded(ratios) == encoded(old_arm["anchor_response_ohm"]), "same anchor resistances")
            grids = []
            for (q, (xs, vi)), ratio in zip(diffs, ratios, strict=True):
                bounds = xs[0], xs[-1]
                y = Range((xs, vi), Q(0), bounds)
                x = Range((xs, [(0, i) for _, i in vi]), ratio, bounds)
                grids.append((q, y, x))
            result = fit(grids, radius, tolerance, plan["maximum_shift_splits"])
            windows[window] = result | {"gain_one_residual_V": old_arm["fits"]["shared"]["minimum_residual_V"],
                                        "anchor_response_ohm": ratios}
        out[str(cell)] = windows
    return marker | {"cells": out}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, context, previous, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh pulse gain study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned gain method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(plan, context, previous, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned first gain capture")
    if args.action == "replay":
        require(result.read_bytes() == encoded(evaluate(plan, context, previous, marker)), "byte-identical pulse gain replay")
        print(args.study_sha256)
    else:
        from audit_gain import audit
        report = audit(plan, context, previous, load(result), marker)
        sys.stdout.buffer.write(encoded(report | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
