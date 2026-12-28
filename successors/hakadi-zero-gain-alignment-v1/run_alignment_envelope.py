"""Certify translation-dependent and fixed-background zero-gain Hakadi fits."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import groupby, pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
REFIT = HERE.with_name("hakadi-continuous-refit-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-continuous-refit-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_alignment_envelope.py", "audit_alignment_envelope.py",
         "tests/test_alignment_envelope.py")

sys.path.insert(0, str(REFIT))
import run_refit as parent
from run_refit import claim, digest, encoded, load, require
from run_continuous import CHARGE, TICKS, interpolate, static_profile
from run_common import prior


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["refit_receipt_sha256"]
    require(digest(RECEIPT) == pin, "pinned refit receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
            and receipt["exact_replay"] and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "same verified refit evidence")
    path = REFIT / "results/study.json"
    require(digest(path) == receipt["study_sha256"] and digest(REFIT / "freeze.json") == receipt["freeze_sha256"],
            "pinned refit results")
    _, affine, context, _, _, _, method = parent.bind()
    require(load(REFIT / "freeze.json") == method, "same refit method")
    freeze = {"study": plan["study"], "refit_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, affine, context, load(path), freeze


def source_traces(context):
    _, _, static, roles = context
    points = prior.points(static, roles)
    traces = {}
    for role in roles:
        charge, pairs = static_profile(points[role["name"]])
        traces[role["cell"], role["label_rate_C"]] = ([Q(q, CHARGE) for q in charge], [Q(v, TICKS) for v, _ in pairs])
    return traces


def hull(points, upper):
    sign = -1 if upper else 1
    result = []
    for p in points:
        while len(result) > 1:
            a, b = result[-2:]
            turn = (b[0]-a[0])*(p[1]-b[1])-(p[0]-b[0])*(b[1]-a[1])
            if sign*turn > 0:
                break
            result.pop()
        result.append(p)
    return result


def slopes(chain):
    return [(b[1]-a[1])/(b[0]-a[0]) for a, b in pairwise(chain)]


def tight_support(top, bottom, slope, hi, lo):
    if hi == lo:
        return []
    highs = [p for p in top if p[1]-slope*p[0] == hi]
    lows = [p for p in bottom if p[1]-slope*p[0] == lo]
    for a, b in ((highs, lows), (lows, highs)):
        for point in a:
            if b[0][0] <= point[0] <= b[-1][0]:
                for edge in (b[0], b[-1]):
                    if edge[0] == point[0]:
                        return [edge, point]
                return [b[0], point, b[-1]]
    raise ValueError("affine hull optimum must have overlapping active charges")


def minimax(points):
    """Exact affine minimax fit and a lower certificate."""
    upper, lower = [], []
    for _, run in groupby(sorted(points), key=lambda p: p[0]):
        samples = list(run)
        lower.append(samples[0])
        upper.append(samples[-1])
    require(len(upper) >= 2, "nonzero-width affine domain")
    top, bottom = hull(upper, True), hull(lower, False)
    edges_top, edges_bottom = slopes(top), slopes(bottom)
    reversed_top = [-m for m in edges_top]

    def at(m):
        hi = top[bisect_right(reversed_top, -m)]
        lo = bottom[bisect_right(edges_bottom, m)]
        return hi[1]-m*hi[0], lo[1]-m*lo[0]

    gradient = min({*edges_top, *edges_bottom}, key=lambda m: (at(m)[0]-at(m)[1], m))
    hi, lo = at(gradient)
    return {"minimum_V": (hi-lo)/2, "slope_V_per_Ah": gradient, "intercept_V": (hi+lo)/2,
            "support": tight_support(top, bottom, gradient, hi, lo)}


class Difference:
    def __init__(self, a, b, q0, q1, radius):
        lo, hi = q0-radius, q1+radius
        knots = {lo, hi, q0+radius, q1-radius}
        for xs, _ in (a, b):
            require(xs[0] <= lo < hi <= xs[-1], "complete translated charge support")
            knots.update(xs[bisect_right(xs, lo):bisect_left(xs, hi)])
        self.x = sorted(knots)
        self.y = [interpolate(*a, x)-interpolate(*b, x) for x in self.x]
        self.inner = q0+radius, q1-radius
        i, j = bisect_left(self.x, self.inner[0]), bisect_right(self.x, self.inner[1])
        core = list(zip(self.x[i:j], self.y[i:j], self.x[i:j], strict=True))
        hull_core = sorted(set(hull(core, True) + hull(core, False)))
        self.fit_x = self.x[:i] + [p[0] for p in hull_core] + self.x[j:]
        self.fit_y = self.y[:i] + [p[1] for p in hull_core] + self.y[j:]

    def fit(self, left, right):
        require(left <= self.inner[0] < self.inner[1] <= right, "window contains the common hull support")
        x, y = self.fit_x, self.fit_y
        start, stop = bisect_right(x, left), bisect_left(x, right)
        interior = list(zip(x[start:stop], y[start:stop], x[start:stop], strict=True))
        points = [(q, interpolate(self.x, self.y, q), q) for q in (left, right)] + interior
        return minimax(points)

    def fixed(self, q0, q1, radius):
        vertices = [(q, y, x) for x, y in zip(self.x, self.y, strict=True)
                    for q in (max(q0, x-radius), min(q1, x+radius))]
        return minimax(vertices)


def enclose(plan, curve, q0, q1, radius, archived):
    leaves = {}
    samples = {}

    def point(s):
        if s not in samples:
            samples[s] = curve.fit(q0+s, q1+s)
        return samples[s]

    def add(path, a, b):
        common = curve.fit(q0+b, q1+a)
        union = curve.fit(q0+a, q1+b)
        leaves[path] = {"shift_Ah": [a, b], "intersection": common, "union": union}
        point((a+b)/2)
        xs = [p[2] for p in union["support"]]
        if xs:
            l, u = max(a, max(xs)-q1), min(b, min(xs)-q0)
            if l <= u:
                require(point((l+u)/2)["minimum_V"] == union["minimum_V"], "contained union certificate attains upper error")

    for s in (-radius, radius, *archived):
        require(-radius <= s <= radius, "admitted predecessor shift")
        sample = point(s)
        if s in archived:
            require(sample["minimum_V"] == archived[s], "same exact archived zero-gain optimum")
    add("", -radius, radius)
    uniform = leaves[""]["union"]
    target = Q(plan["extrema_width_V"])
    for step in range(plan["maximum_shift_splits_per_cell"]+1):
        lo_leaf = min(leaves, key=lambda p: (leaves[p]["intersection"]["minimum_V"], len(p), p))
        hi_leaf = min(leaves, key=lambda p: (-leaves[p]["union"]["minimum_V"], len(p), p))
        lo, hi = leaves[lo_leaf]["intersection"]["minimum_V"], leaves[hi_leaf]["union"]["minimum_V"]
        smin = min(samples, key=lambda s: (samples[s]["minimum_V"], s))
        smax = min(samples, key=lambda s: (-samples[s]["minimum_V"], s))
        emin, emax = samples[smin]["minimum_V"], samples[smax]["minimum_V"]
        require(lo <= emin <= emax <= hi, "ordered attained global brackets")
        if max(emin-lo, hi-emax) <= target or step == plan["maximum_shift_splits_per_cell"]:
            break
        leaf = lo_leaf if emin-lo >= hi-emax else hi_leaf
        a, b = leaves.pop(leaf)["shift_Ah"]
        mid = (a+b)/2
        add(leaf+"0", a, mid)
        add(leaf+"1", mid, b)
    return {"best_refitted_V": [lo, emin], "worst_refitted_V": [emax, hi],
            "best_witness": {"shift_Ah": smin, **samples[smin]}, "worst_witness": {"shift_Ah": smax, **samples[smax]},
            "fixed_absolute": uniform, "cover": [{"path": p, **leaves[p]} for p in sorted(leaves)],
            "archived": [{"shift_Ah": s, **samples[s]} for s in sorted(archived)],
            "additional_splits": step, "target_met": max(emin-lo, hi-emax) <= target}


def settings(affine, refit, cell):
    qs = list(map(Q, affine["anchors_Ah"]))
    radius = Q(affine["shared_shift_radius_Ah"])
    threshold = Q(affine["comparison_residual_V"])
    previous = {}
    for window in affine["response_windows"]:
        zero = refit["windows"][window]["cellwise"][str(cell)]["zero"]
        lo, hi = map(Q, zero["minimum_V"])
        require(lo == hi, "exact archived zero-gain value")
        shift = Q(zero["witnesses"][0]["fit"]["shift_Ah"])
        previous[shift] = hi
    return qs[0], qs[-1], radius, threshold, previous


def evaluate(plan, affine, context, refit, marker):
    traces = source_traces(context)
    outcomes = {}
    for cell in affine["cells"]:
        q0, q1, radius, threshold, previous = settings(affine, refit, cell)
        curve = Difference(traces[cell, 1], traces[cell, 2], q0, q1, radius)
        data = enclose(plan, curve, q0, q1, radius, previous)
        fixed = curve.fixed(q0, q1, radius)
        outcomes[str(cell)] = {**data, "fixed_nominal": fixed,
                               "all_refitted_at_threshold": data["worst_refitted_V"][1] <= threshold,
                               "refitted_failure_witness": data["worst_refitted_V"][0] > threshold,
                               "fixed_nominal_at_threshold": fixed["minimum_V"] <= threshold}
        print(f"Finished cell {cell}", file=sys.stderr, flush=True)
    return {**marker, "cells": outcomes}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, affine, context, refit, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh alignment envelope")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned alignment-envelope method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        require(load(first) == marker and digest(result) == args.study_sha256, "pinned alignment-envelope capture")
    if args.action == "audit":
        from audit_alignment_envelope import audit
        print(encoded(audit(plan, affine, context, refit, marker, result, settings)).decode(), end="")
        return
    value = evaluate(plan, affine, context, refit, marker)
    if args.action == "capture":
        claim(result, value)
    else:
        require(result.read_bytes() == encoded(value), "byte-identical alignment envelope")
    print(digest(result))


if __name__ == "__main__":
    main()
