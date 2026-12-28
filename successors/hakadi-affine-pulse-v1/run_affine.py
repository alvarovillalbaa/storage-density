"""Certify a pulse-shape fit after removing an affine charge background."""

import argparse
from bisect import bisect_right
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import combinations, groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
GAIN = HERE.with_name("hakadi-pulse-gain-v1")
sys.path.insert(0, str(GAIN))
import run_gain as parent
from run_gain import CHARGE, Range, difference_grid, interp, parse, static_profile, summarize
from run_gain import claim, digest, encoded, load, prior, require

RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-pulse-gain-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_affine.py", "audit_affine.py")
FIXED = {"zero": Q(0), "unit": Q(1)}


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["previous_receipt_sha256"], "pinned prior gain receipt")
    checked = load(RECEIPT)
    pins = checked["files_sha256"]
    shape = checked["shape_replay"]
    require(checked["status"] == shape["status"] == "PASS" and
            all(digest(OWNER / p) == h for files in (pins, shape["additional_files_sha256"]) for p, h in files.items()),
            "same gain and shape evidence")
    old, context, previous, prior_freeze = parent.bind()
    prefix = GAIN.relative_to(OWNER).as_posix()
    require(load(GAIN / "freeze.json") == prior_freeze and
            checked["study_sha256"] == pins[f"{prefix}/results/study.json"] and
            checked["freeze_sha256"] == pins[f"{prefix}/freeze.json"], "same frozen constant-offset comparison")
    require(plan["cells"] == old["cell_ids"] and plan["anchors_Ah"] == old["charge_anchors_Ah"] and
            all(plan[k] == old[k] for k in ("response_windows", "shared_shift_radius_Ah",
                                           "pulse_charge_model", "comparison_residual_V")) and
            plan["gain_arms"] == ["zero", "unit", "free_nonnegative"], "identical measured roles and shift support")
    method = {"study": plan["study"], "previous_receipt_sha256": plan["previous_receipt_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, context, previous, method


def contrasts(anchors):
    yield (), ()
    for i, j, k in combinations(range(len(anchors)), 3):
        y = (anchors[j] - anchors[i]) / (anchors[k] - anchors[i])
        for sign in (-1, 1):
            yield (i, j, k, sign), ((y-1)*sign/2, Q(sign, 2), -y*sign/2)


def lower_lines(volts, predictions, triples):
    yield Q(0), Q(0), ()
    for key, weights in triples[1:]:
        interval = [(volts[i], predictions[i], w) for i, w in zip(key[:3], weights, strict=True)]
        intercept = sum(w*v[w < 0] for v, _, w in interval)
        slope = -sum(w*p[w > 0] for _, p, w in interval)
        yield slope, intercept, key


def minimum(lines, fixed):
    if fixed is not None:
        value, key = max((b + m*fixed, key) for m, b, key in lines)
        return value, fixed, [(key, Q(1))]
    hull, cuts = [], []
    for _, group in groupby(sorted(lines), key=lambda x: x[0]):
        slope, intercept, key = line = max(group)
        start = None
        while hull:
            m, b, _ = hull[-1]
            start = (b-intercept)/(slope-m)
            if len(hull) == 1 or start > cuts[-1]:
                break
            hull.pop()
            cuts.pop()
        hull.append(line)
        cuts.append(start)
    initial = bisect_right(cuts[1:], 0)
    for i in range(initial, len(hull)):
        m, b, key = hull[i]
        if m < 0:
            continue
        gain = Q(0) if i == initial else cuts[i]
        dual = [(key, Q(1))]
        if gain and m:
            before, _, previous_key = hull[i-1]
            dual = [(previous_key, m/(m-before)), (key, -before/(m-before))]
        return b + gain*m, gain, dual
    raise ValueError("the zero contrast must support a minimum")


def attainable(shift, optimum, gain, volts, predictions, anchors):
    values = [v[0]-gain*p[0] for v, p in zip(volts, predictions, strict=True)]
    slope = max((values[j]-values[i]-2*optimum)/(anchors[j]-anchors[i])
                for i, j in combinations(range(len(values)), 2))
    detrended = [v-slope*(q-anchors[0]) for q, v in zip(anchors, values, strict=True)]
    bias = (min(detrended)+max(detrended))/2
    residuals = [value-bias for value in detrended]
    require(max(map(abs, residuals)) == optimum, "the attained affine fit closes the point lower bound")
    return {"shift_Ah": shift, "gain": gain, "offset_V": bias, "slope_V_per_Ah": slope,
            "maximum_residual_V": optimum, "residuals_V": residuals}


def fit(grids, anchors, triples, plan, arm):
    radius, target = Q(plan["shared_shift_radius_Ah"]), Q(plan["fit_width_target_V"])
    fixed = FIXED.get(arm)

    def ranges(a, b):
        return tuple(zip(*[(y.interval(q+a*CHARGE, q+b*CHARGE), p.interval(q+a*CHARGE, q+b*CHARGE))
                           for q, y, p in grids], strict=True))

    def point(s):
        volts, predictions = ranges(s, s)
        score, gain, _ = minimum(lower_lines(volts, predictions, triples), fixed)
        return attainable(s, score, gain, volts, predictions, anchors)

    def rank(p):
        return p["maximum_residual_V"], p["shift_Ah"], p["gain"]

    best = min((point(s) for s in (-radius, Q(0), radius)), key=rank)
    leaves = []

    def cover(a, b):
        value, gain, dual = minimum(lower_lines(*ranges(a, b), triples), fixed)
        heappush(leaves, (value, a, b, gain, dual))

    cover(-radius, radius)
    for _ in range(plan["maximum_shift_splits_per_fit"]):
        if best["maximum_residual_V"] - leaves[0][0] <= target:
            break
        _, low, high, _, _ = heappop(leaves)
        mid = (low+high)/2
        for a, b in ((low, mid), (mid, high)):
            best = min(best, point((a+b)/2), key=rank)
            cover(a, b)

    lower, upper = leaves[0][0], best["maximum_residual_V"]
    require(0 <= lower <= upper, "certified continuous affine-fit bounds")
    return {"minimum_residual_V": [lower, upper], "width_target_met": upper-lower <= target, "witness": best,
            "cover": [{"shift_Ah": [a, b], "lower_V": val, "relaxed_gain": gain, "dual": dual}
                      for val, a, b, gain, dual in sorted(leaves, key=lambda x: x[1])]}


def evaluate(plan, context, previous, marker):
    pulse_plan, archives, source, roles = context
    points = prior.points(source, roles)
    traces = {}
    for role in roles:
        q, vi = static_profile(points[role["name"]])
        v, i = zip(*vi, strict=True)
        traces[role["cell"], role["label_rate_C"]] = q, v, i
    anchors = list(map(Q, plan["anchors_Ah"]))
    radius = Q(plan["shared_shift_radius_Ah"])
    triples = tuple(contrasts(anchors))
    cells = {}
    for cell, payload in archives.items():
        old = previous["cells"][str(cell)]
        pulses = summarize(parse(payload), pulse_plan)
        require(encoded(pulses) == encoded(old["pulse_windows"]), "the same measured pulse summary")
        charge = [p["charge_Ah"][plan["pulse_charge_model"]] for p in pulses]
        diffs = [(q*CHARGE, difference_grid((traces[cell, 1], traces[cell, 2]),
                                           (q-radius)*CHARGE, (q+radius)*CHARGE)) for q in anchors]
        cells[str(cell)] = cell_fit = {"windows": {}}
        for window in plan["response_windows"]:
            measured = [p["response"][window]["resistance_ohm"] for p in pulses]
            ratios = [interp(charge, measured, q) for q in anchors]
            old_arm = old["transfer"][f"{plan['pulse_charge_model']}:{window}"]
            require(encoded(ratios) == encoded(old_arm["anchor_response_ohm"]), "same pulse resistances at each charge")
            grids = []
            for (q, (xs, vi)), ratio in zip(diffs, ratios, strict=True):
                bounds = xs[0], xs[-1]
                grids.append((q, Range((xs, vi), Q(0), bounds), Range((xs, [(0, i) for _, i in vi]), ratio, bounds)))
            if "zero" not in cell_fit:
                cell_fit["zero"] = fit(grids, anchors, triples, plan, "zero")
            cell_fit["windows"][window] = {"anchor_response_ohm": ratios,
                                         **{arm: fit(grids, anchors, triples, plan, arm)
                                            for arm in plan["gain_arms"] if arm != "zero"}}
    return marker | {"cells": cells}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, context, previous, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh affine pulse study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned affine pulse method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(result, evaluate(plan, context, previous, marker))
        print(digest(result))
        return
    require(load(first) == marker and digest(result) == args.study_sha256, "pinned first affine pulse result")
    if args.action == "replay":
        require(result.read_bytes() == encoded(evaluate(plan, context, previous, marker)), "byte-identical affine pulse replay")
        print(args.study_sha256)
    else:
        from audit_affine import audit
        check = audit(plan, context, previous, load(result), marker)
        sys.stdout.buffer.write(encoded(check | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
