"""Verify the frozen refinement certificate against literal source curves."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from itertools import accumulate, pairwise

from audit_affine import independent_differences
from audit_common import direct_residual, rectangle
from audit_pulse import SCALE, TICK_CHARGE, extrema, linear, read_pulses
from run_common import prior, require


def signed_line(anchors, curves, ratios, interval, key, correlated):
    a, b = interval
    require(len(key) == 4, "signed chord key")
    i, j, k, sign = key
    require(0 <= i < j < k < len(anchors) and sign in (-1, 1), "valid chord anchors")
    left, right = anchors[j]-anchors[i], anchors[k]-anchors[j]
    weights = (-right, left+right, -left)
    weights = [w*sign/(2*(left+right)) for w in weights]
    terms = [(anchors[n], *curves[n], ratios[n], w) for n, w in zip((i, j, k), weights, strict=True)]
    if correlated:
        shifts = {a, b}
        for q, knots, _, _, _, _ in terms:
            shifts.update(x-q for x in knots[bisect_right(knots, q+a):bisect_left(knots, q+b)])
        evaluations = [(sum(w*linear(x, dv, q+s) for q, x, dv, _, _, w in terms),
                        -sum(w*r*linear(x, di, q+s) for q, x, _, di, r, w in terms))
                       for s in shifts]
        return min(v for v, _ in evaluations), min(p for _, p in evaluations)
    volt, pulse = Q(0), Q(0)
    for q, x, dv, di, ratio, w in terms:
        volt += w*extrema((x, dv), q+a, q+b)[w < 0]
        pulse -= w*ratio*extrema((x, di), q+a, q+b)[w > 0]
    return volt, pulse


def audit_bounds(plan, fit, anchors, curves, ratios, radius, traces, baselines, previous_cover):
    shared = len(baselines) == 2
    cover = fit["cover"]
    start_count = len(previous_cover)
    budget = plan["maximum_additional_shared_splits" if shared else "maximum_additional_separate_splits"]
    additions = len(cover)-start_count
    require(0 <= additions <= budget, "registered refinement budget")
    if shared:
        paths = sorted(leaf["path"] for leaf in cover)
        previous = {leaf["path"] for leaf in previous_cover}
        require(all(not b.startswith(a) for a, b in pairwise(paths))
                and all(any(p[:i] in previous for i in range(len(p)+1)) for p in paths)
                and sum(Q(1, 2**len(p)) for p in paths) == 1, "full disjoint refinement of shared cover")
    else:
        intervals = sorted(tuple(map(Q, leaf["shifts_Ah"][0])) for leaf in cover)
        previous_edges = {Q(edge) for leaf in previous_cover for edge in leaf["shift_Ah"]}
        require(intervals[0][0] == -radius and intervals[-1][1] == radius
                and all(a < b for a, b in intervals)
                and all(b == c for (_, b), (c, _) in pairwise(intervals))
                and previous_edges <= {s for interval in intervals for s in interval},
                "full contiguous refinement of separate cover")

    @lru_cache(maxsize=512)
    def line(cell, interval, key, correlated):
        require(type(correlated) is bool, "boolean contrast mode")
        if not key:
            require(not correlated, "zero contrast")
            return Q(0), Q(0)
        if correlated:
            require(interval[1]-interval[0] <= Q(plan["maximum_contrast_interval_Ah"]),
                    "same-shift contrast within registered width")
        return signed_line(anchors, curves[cell], ratios[cell], interval, key, correlated)

    minimums, correlated_terms = [], 0
    for leaf in cover:
        box = [tuple(map(Q, interval)) for interval in leaf["shifts_Ah"]]
        require(len(box) == len(baselines) and all(-radius <= a < b <= radius for a, b in box),
                "admissible shift intervals")
        if shared:
            require(box == rectangle(leaf["path"], radius), "canonical dyadic rectangle")
        dual = [(tuple(k), Q(w), tightened) for k, w, tightened in leaf["dual"]]
        require(1 <= len(dual) <= 2 and sum(w for _, w, _ in dual) == 1
                and all(w > 0 for _, w, _ in dual), "convex dual weights")
        intercept, slope = Q(0), Q(0)
        for key, weight, tightened in dual:
            if key == (0,):
                require(tightened is False, "zero floor")
                continue
            require(key and 1 <= key[0] <= len(box), "valid specimen index")
            i = key[0]-1
            b, m = line(i, box[i], key[1:], tightened)
            intercept += weight*(b-baselines[i][1])
            slope += weight*m
            correlated_terms += int(tightened)
        lower = Q(leaf["lower_V"])
        require(intercept == lower and lower >= 0 and slope >= 0, "uniform lower bound for every nonnegative gain")
        minimums.append(lower)

    achieved = [direct_residual(w, radius, anchors, ratio, trace)
                for w, ratio, trace in zip(fit["witnesses"], ratios, traces, strict=True)]
    require(len({gain for gain, _ in achieved}) == 1, "one gain for the verified witness")
    lower = min(minimums)
    upper = max(Q(0), *(residual-bounds[0] for (_, residual), bounds in zip(achieved, baselines, strict=True)))
    met = upper-lower <= Q(plan["shared_width_V" if shared else "separate_width_V"])
    require(0 <= lower <= upper and list(map(Q, fit["minimum_V"])) == [lower, upper]
            and fit["width_target_met"] == met and (met or additions == budget), "global enclosure and stop rule")
    return {"minimum_V": [lower, upper], "width_target_met": met, "verified_leaves": len(cover),
            "added_splits": additions, "correlated_dual_terms": correlated_terms,
            "literal_anchor_residuals_verified": len(achieved)*len(anchors)}


def audit(plan, affine, context, source, archived, study, marker):
    pulse_plan, archives, static, roles = context
    anchors = list(map(Q, affine["anchors_Ah"]))
    radius = Q(affine["shared_shift_radius_Ah"])
    cells = affine["cells"]
    require(all(study[k] == v for k, v in marker.items())
            and set(study["windows"]) == set(affine["response_windows"]), "complete frozen window roster")
    raw = prior.points(static, roles)
    traces_by_role = {}
    for role in roles:
        rows = raw[role["name"]]
        increments = ((t1-t0)*(i1+i0) for (t0, _, i0), (t1, _, i1) in pairwise(rows))
        charge = [Q(tick, TICK_CHARGE) for tick in accumulate(increments, initial=0)]
        traces_by_role[role["cell"], role["label_rate_C"]] = (
            charge, [Q(v, SCALE) for _, v, _ in rows], [Q(i, SCALE) for _, _, i in rows])
    traces = [(traces_by_role[cell, 1], traces_by_role[cell, 2]) for cell in cells]
    curves = [list(independent_differences(pair, anchors, radius)) for pair in traces]
    pulses = [read_pulses(archives[cell], pulse_plan)[1] for cell in cells]
    checked = {}
    for window, outcome in study["windows"].items():
        require(set(outcome["separate"]) == set(map(str, cells)), "both separate specimen optima")
        ratios = [[linear([p["charge_Ah"][affine["pulse_charge_model"]] for p in records],
                          [p["response"][window]["resistance_ohm"] for p in records], q)
                   for q in anchors] for records in pulses]
        separate = {}
        for i, cell in enumerate(map(str, cells)):
            old = source["cells"][cell]["windows"][window]
            require(ratios[i] == list(map(Q, old["anchor_response_ohm"])) and min(ratios[i]) > 0,
                    "same positive measured pulse profile")
            separate[cell] = audit_bounds(plan, outcome["separate"][cell], anchors, [curves[i]], [ratios[i]], radius,
                                          [traces[i]], [(Q(0), Q(0))], old["free_nonnegative"]["cover"])
        baselines = [separate[str(cell)]["minimum_V"] for cell in cells]
        shared = audit_bounds(plan, outcome["shared"], anchors, curves, ratios, radius, traces, baselines,
                              archived["windows"][window]["cover"])
        checked[window] = {"separate": separate, "shared": shared}
    return {"status": "PASS", "outcomes": checked}
