"""Verify the affine pulse bounds using independently reconstructed source curves."""

from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate, combinations, pairwise

from audit_pulse import SCALE, TICK_CHARGE, extrema, linear, read_pulses
from run_pulse import encoded, prior, require


def independent_differences(traces, anchors, radius):
    a, b = traces
    for q in anchors:
        lo, hi = q-radius, q+radius
        require(all(p[0][0] <= lo < hi <= p[0][-1] for p in (a, b)), "no source extrapolation")
        knots = sorted({lo, hi}.union(*(x[bisect_right(x, lo):bisect_left(x, hi)] for x, _, _ in (a, b))))
        dv = [linear(a[0], a[1], x)-linear(b[0], b[1], x) for x in knots]
        di = [linear(b[0], b[2], x)-linear(a[0], a[2], x) for x in knots]
        yield knots, dv, di


def contrast_lines(anchors, volt, pulse):
    lines = {(): (Q(0), Q(0))}
    for i, j, k in combinations(range(len(anchors)), 3):
        x, y = anchors[j]-anchors[i], anchors[k]-anchors[j]
        span = x+y
        # A chord difference cancels any affine drift in the retained anchors.
        lines[i, j, k, 1] = ((span*volt[j][0]-y*volt[i][1]-x*volt[k][1])/(2*span),
                             (y*pulse[i][0]+x*pulse[k][0]-span*pulse[j][1])/(2*span))
        lines[i, j, k, -1] = ((x*volt[k][0]+y*volt[i][0]-span*volt[j][1])/(2*span),
                              (span*pulse[j][0]-y*pulse[i][1]-x*pulse[k][1])/(2*span))
    return lines


def audit_certificate(proof, lines, arm):
    gain, lower = Q(proof["relaxed_gain"]), Q(proof["lower_V"])
    require(gain >= 0 and lower >= 0, "nonnegative gain and lower bound")
    if arm != "free_nonnegative":
        require(gain == int(arm == "unit"), "frozen comparison coefficient")
    require(max(b+m*gain for b, m in lines.values()) == lower, "attaining point on relaxed envelope")
    dual = [(tuple(k), Q(w)) for k, w in proof["dual"]]
    require(1 <= len(dual) <= 2 and sum(w for _, w in dual) == 1
            and all(k in lines and w > 0 for k, w in dual), "convex combination of direct constraints")
    b = sum(w*lines[k][0] for k, w in dual)
    m = sum(w*lines[k][1] for k, w in dual)
    require(b+m*gain == lower, "exact dual lower residual")
    if arm == "free_nonnegative":
        require(m >= 0 and m*gain == 0, "lower residual uniform over nonnegative gain")
    return lower


def audit_fit(plan, fit, arm, traces, diffs, anchors, ratios, counts):
    radius = Q(plan["shared_shift_radius_Ah"])
    cursor = -radius
    lower = []
    for leaf in fit["cover"]:
        a, b = map(Q, leaf["shift_Ah"])
        require(a == cursor < b <= radius, "contiguous shift cover")
        cursor = b
        voltage, pulse = [], []
        for q, ratio, (knots, dv, di) in zip(anchors, ratios, diffs, strict=True):
            voltage.append(extrema((knots, dv), q+a, q+b))
            u, v = extrema((knots, di), q+a, q+b)
            pulse.append((ratio*u, ratio*v))
        lines = contrast_lines(anchors, voltage, pulse)
        lower.append(audit_certificate(leaf, lines, arm))
        counts["contrast_lines_checked"] += len(lines)
    require(cursor == radius and 1 <= len(lower) <= plan["maximum_shift_splits_per_fit"]+1, "full shift domain and budget")
    counts["shift_intervals_verified"] += len(lower)

    witness = fit["witness"]
    s, g, offset, slope = [Q(witness[k]) for k in ("shift_Ah", "gain", "offset_V", "slope_V_per_Ah")]
    require(abs(s) <= radius and g >= 0 and (arm == "free_nonnegative" or g == int(arm == "unit")),
            "admissible gain and shared charge translation")
    a, b = traces
    residuals = []
    for q, r in zip(anchors, ratios, strict=True):
        va, vb = linear(a[0], a[1], q+s), linear(b[0], b[1], q+s)
        ia, ib = linear(a[0], a[2], q+s), linear(b[0], b[2], q+s)
        residuals.append(va-vb-g*r*(ib-ia)-offset-slope*(q-anchors[0]))
    lo, hi = min(lower), max(map(abs, residuals))
    met = hi-lo <= Q(plan["fit_width_target_V"])
    require(list(map(Q, witness["residuals_V"])) == residuals and Q(witness["maximum_residual_V"]) == hi
            and 0 <= lo <= hi and list(map(Q, fit["minimum_residual_V"])) == [lo, hi]
            and fit["width_target_met"] == met and (met or len(lower) == plan["maximum_shift_splits_per_fit"]+1),
            "source-based witness and full minimum enclosure")
    counts["literal_anchor_residuals"] += len(residuals)
    return lo, hi


def audit(plan, context, previous, study, marker):
    pulse_plan, archives, source, roles = context
    require(all(study[k] == v for k, v in marker.items()) and study["cells"].keys() == set(map(str, archives)),
            "same study and complete specimen roster")
    raw = prior.points(source, roles)
    anchors = list(map(Q, plan["anchors_Ah"]))
    radius = Q(plan["shared_shift_radius_Ah"])
    limit = Q(plan["comparison_residual_V"])
    counts, outcomes = Counter(), []
    for cell, payload in archives.items():
        rows, pulses = read_pulses(payload, pulse_plan)
        old = previous["cells"][str(cell)]
        require(rows == old["source_rows"] and encoded(pulses) == encoded(old["pulse_windows"]), "literal measured pulse reconstruction")
        counts["pulse_source_rows"] += rows
        counts["pulses"] += len(pulses)
        traces = {}
        for role in roles:
            if role["cell"] != cell:
                continue
            rows = raw[role["name"]]
            increments = ((t1-t0)*(i1+i0) for (t0, _, i0), (t1, _, i1) in pairwise(rows))
            q = [Q(tick, TICK_CHARGE) for tick in accumulate(increments, initial=0)]
            traces[role["label_rate_C"]] = q, [Q(v, SCALE) for _, v, _ in rows], [Q(i, SCALE) for _, _, i in rows]
            counts["static_source_rows"] += len(rows)
        traces = traces[1], traces[2]
        diffs = list(independent_differences(traces, anchors, radius))
        counts["difference_grid_knots"] += sum(len(x[0]) for x in diffs)
        saved = study["cells"][str(cell)]
        require(saved["windows"].keys() == set(plan["response_windows"]), "both response windows")
        zero = audit_fit(plan, saved["zero"], "zero", traces, diffs, anchors, [Q(0)]*len(anchors), counts)
        for window, arms in sorted(saved["windows"].items()):
            method = plan["pulse_charge_model"]
            ratios = [linear([p["charge_Ah"][method] for p in pulses],
                             [p["response"][window]["resistance_ohm"] for p in pulses], q) for q in anchors]
            require(list(map(Q, arms["anchor_response_ohm"])) == ratios and min(ratios) > 0, "literal source pulse resistance")
            bounds = {"zero": zero}
            for arm in ("unit", "free_nonnegative"):
                bounds[arm] = audit_fit(plan, arms[arm], arm, traces, diffs, anchors, ratios, counts)
            free_lo, free_hi = bounds["free_nonnegative"]
            require(free_lo <= min(zero[1], bounds["unit"][1]), "nested gain fits")
            outcomes.append({"cell": cell, "window": window, "gain_improvement_V": [max(Q(0), zero[0]-free_hi), zero[1]-free_lo],
                             "strict_gain_improvement": free_hi < zero[0],
                             "comparison_25mV": {arm: "within" if hi <= limit else "above" if lo > limit else "unresolved"
                                                 for arm, (lo, hi) in bounds.items()}})
    return {"status": "PASS", "counts": dict(counts), "outcomes": outcomes}
