"""Verify whole-charge and whole-alignment witnesses from literal source rows."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import pairwise

from audit_continuous import direct, literal_curves, midpoint_pieces
from audit_pulse import linear
from run_refit import digest, inputs, load, require


def channels(role, q, x):
    a, b, pulse, _ = role
    va, vb = linear(a[0], a[1], x), linear(b[0], b[1], x)
    ia, ib = linear(a[0], a[2], x), linear(b[0], b[2], x)
    return va-vb, (ib-ia)*linear(*pulse, q)


def certified_lower(role, support, terms):
    total = constant = gradient = Q(0)
    require(1 <= len(terms) <= 2, "one or two lower lines")
    for key, raw in terms:
        weight = Q(raw)
        require(weight > 0, "positive lower certificate weight")
        total += weight
        if not key:
            continue
        *indices, sign = key
        require(sign in (-1, 1) and len(indices) in (2, 3) and sorted(set(indices)) == indices
                and 0 <= indices[0] < indices[-1] < len(support), "valid contrast support")
        points = [support[i] for i in indices]
        a, c = points[0][0], points[-1][0]
        if len(points) == 2:
            require(a == c, "vertical contrast")
            coeff = [-Q(sign, 2), Q(sign, 2)]
        else:
            b = points[1][0]
            require(a < b < c, "interior chord contrast")
            coeff = [Q(sign, 2)*(b-c)/(c-a), Q(sign, 2), Q(sign, 2)*(a-b)/(c-a)]
        require(sum(coeff) == sum(w*p[0] for w, p in zip(coeff, points, strict=True)) == 0
                and sum(map(abs, coeff)) == 1, "unit signed stencil cancels affine background")
        for w, (q, x) in zip(coeff, points, strict=True):
            v, p = channels(role, q, x)
            constant += w*v*weight
            gradient -= w*p*weight
    require(total == 1 and gradient >= 0, "uniform lower bound over nonnegative gains")
    return constant


def maxima(anchors, role, radius, shift, parameters):
    lo, hi = anchors[0], anchors[-1]
    a, b, pulse, _ = role
    gain, offset, slope = parameters
    checked = {"sloped_quadratics": 0, "fixed_charge_vertices": 0}
    largest = Q(0)
    for s in ((-radius, radius) if shift is None else (shift,)):
        fit = gain, s, offset, slope
        for points, _ in midpoint_pieces(lo, hi, lo, a, b, pulse, fit):
            largest = max(largest, *(abs(y) for _, y in points))
            checked["sloped_quadratics"] += 1
    if shift is None:
        for q in (lo, *(z for z in pulse[0] if lo < z < hi), hi):
            low, high = q-radius, q+radius
            knots = {low, high}
            for xs, *_ in (a, b):
                knots.update(xs[bisect_right(xs, low):bisect_left(xs, high)])
            for x in knots:
                y = direct(q, lo, a, b, pulse, (gain, x-q, offset, slope))
                largest = max(largest, abs(y))
            checked["fixed_charge_vertices"] += len(knots)
    return largest, checked


def check_case(plan, anchors, role, radius, shift, record):
    a, b = anchors[0], anchors[-1]
    shifts = (-radius, Q(0), radius) if shift is None else [shift]
    support = [tuple(map(Q, p)) for p in record["support_Ah"]]

    def admitted(point):
        q, x = point
        return a <= q <= b and (abs(x-q) <= radius if shift is None else x-q == shift)

    seeds = {(q, q+s) for q in anchors for s in shifts}
    require(support == sorted(set(support)) and seeds <= set(support) and all(map(admitted, support)),
            "registered support and charge domain")
    lower = certified_lower(role, support, record["dual"])
    witness = record["witness"]
    gain, offset, slope = parameters = tuple(Q(witness["fit"][k])
                                             for k in ("gain", "offset_V", "slope_V_per_Ah"))
    q, x = point = tuple(map(Q, witness["point_Ah"]))
    require(gain >= 0 and admitted(point), "admissible whole-domain witness")
    v, p = channels(role, q, x)
    signed = Q(witness["signed_V"])
    require(signed == v-gain*p-offset-slope*(q-a), "literal witness ordinate")
    upper, counts = maxima(anchors, role, radius, shift, parameters)
    require(0 <= lower <= upper == abs(signed) and [lower, upper] == list(map(Q, record["minimum_V"])),
            "exact continuous bracket")
    target = Q(plan["width_target_V"])
    history = record["history"]
    stop = record["stopped"]
    require(1 <= len(history) <= plan["maximum_rounds_per_fit"] and history[-1]["minimum_V"] == record["minimum_V"]
            and len(support) == len(seeds)+len(history)-1, "complete registered refinement history")
    require((stop == "target" and upper-lower <= target)
            or (stop == "round_budget" and len(history) == plan["maximum_rounds_per_fit"] and upper-lower > target)
            or (stop == "no_new_support" and upper-lower > target), "registered refinement stop")
    for i, row in enumerate(history):
        require(row["support_points"] == len(seeds)+i, "one new point per refinement")
    for old, new in pairwise(history):
        lo, hi = map(Q, old["minimum_V"])
        later_lo, later_hi = map(Q, new["minimum_V"])
        require(0 <= lo <= later_lo <= later_hi <= hi and hi-lo > target, "nested refinement enclosure")
    return lower, upper, {**counts, "dual_terms": len(record["dual"])}


def audit(plan, affine, context, source, archived, baseline, marker, path):
    result = load(path)
    radius = Q(affine["shared_shift_radius_Ah"])
    require(all(result[k] == v for k, v in marker.items()) and Q(result["radius_Ah"]) == radius
            and Q(result["threshold_V"]) == Q(affine["comparison_residual_V"])
            and set(result["windows"]) == set(affine["response_windows"]), "registered domains and study")
    counts = {"witnesses": 0, "sloped_quadratics": 0, "fixed_charge_vertices": 0, "dual_terms": 0}
    for window, anchors, roles in inputs(affine, context, source, archived, literal_curves):
        cells = list(map(str, affine["cells"]))
        require(set(result["windows"][window]) == set(cells), "complete cell roster")
        for cell, role in zip(cells, roles, strict=True):
            old = baseline["cells"][cell]
            shifts = {"all_shifts": None, "minus_radius": -radius, "plus_radius": radius,
                      "worst_zero_gain": Q(old["worst_witness"]["shift_Ah"])}
            row = result["windows"][window][cell]
            require(set(row["cases"]) == set(shifts), "complete robust and refit comparisons")
            fit_bounds = {}
            for name, s in shifts.items():
                lo, hi, pieces = check_case(plan, anchors, role, radius, s, row["cases"][name])
                fit_bounds[name] = lo, hi
                counts["witnesses"] += 1
                for key, value in pieces.items():
                    counts[key] += value
            zero_refit = Q(old["worst_refitted_V"][1])
            lower = max(lo for name, (lo, _) in fit_bounds.items() if name != "all_shifts")
            upper = min(zero_refit, fit_bounds["all_shifts"][1])
            require(Q(row["fixed_zero_gain_V"]) == Q(old["fixed_nominal"]["minimum_V"])
                    and Q(row["worst_refit_zero_gain_upper_V"]) == zero_refit
                    and lower <= upper and list(map(Q, row["worst_refitted_V"])) == [lower, upper],
                    "certified worst refit and inherited baselines")
    return {"status": "PASS", "study_sha256": digest(path), **counts}
