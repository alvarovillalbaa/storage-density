"""Verify the inverse brackets with literal curves and independent strip bounds."""

from collections import Counter
from fractions import Fraction as Q

from audit_robust_pulse import channels, check_case, literal_curves, maxima
from run_robust_pulse import inputs, require


def zero_case(anchors, role, radius, shift, cert):
    a,b = anchors[0],anchors[-1]
    points = [tuple(map(Q, row)) for row in cert["support"]]
    for q, v, x in points:
        require(a <= q <= b and abs(x-q) <= radius and channels(role,q,x)[0] == v,
                "literal zero-gain contrast points")
    if not points:
        lower = Q(0)
    elif len(points) == 2:
        (q,v,_), (r,w,_) = points
        require(q == r, "vertical zero-gain contrast")
        lower = abs(v-w)/2
    else:
        require(len(points) == 3, "three-point zero-gain contrast")
        (q,v,_), (r,w,_), (s,z,_) = points
        require(q < r < s, "ordered zero-gain chord")
        t = (r-q)/(s-q)
        lower = abs(w-(1-t)*v-t*z)/2
    params = tuple(Q(cert["fit"][p]) for p in ("gain", "offset_V", "slope_V_per_Ah"))
    require(params[0] == 0, "registered zero gain")
    upper, counts = maxima(anchors, role, radius, shift, params)
    require(lower == upper and list(map(Q,cert["minimum_V"])) == [lower,upper],
            "exact zero-gain optimum")
    return lower, upper, counts


def check_search(plan, anchors, original, family, result, pulse, counts):
    limit, cut, tolerance = map(Q, (plan["maximum_shift_Ah"], plan["maximum_error_V"], plan["search_width_Ah"]))
    start = Q(0) if family == "nominal_symmetric" else -limit
    expected = start
    attained = excluded = None
    last = None
    for i, probe in enumerate(result["probes"]):
        require(expected is not None, "no additional probes after registered stop")
        end = Q(probe["edge_Ah"])
        begin = -end if family == "nominal_symmetric" else -limit
        require(end == expected and -limit <= begin <= end <= limit
                and list(map(Q,probe["shift_interval_Ah"])) == [begin,end], "registered nested search domain")
        middle = (begin+end)/2
        radius = end-middle
        traces = tuple(([x-middle for x in channel[0]], *channel[1:]) for channel in original[:2])
        role = (*traces, *original[2:])
        shift = Q(0) if begin == end else None
        certificate = probe["certificate"]
        if pulse:
            low, high, stats = check_case(plan, anchors, role, radius, shift, certificate)
        else:
            low, high, stats = zero_case(anchors, role, radius, shift, certificate)
        counts.update(stats)
        counts["probes_verified"] += 1
        if low > cut:
            excluded, last = end, "excluded"
        elif high <= cut:
            attained, last = end, "attained"
        else:
            last = "unresolved"
        require(last == probe["decision"], "decision matches exact bounds")
        expected = None
        if i == 0 and attained is not None:
            expected = limit
        elif last != "unresolved" and attained is not None and excluded is not None and excluded-attained > tolerance:
            expected = (attained+excluded)/2
    stored = (None if result[k] is None else Q(result[k]) for k in ("best_attained_edge_Ah", "first_excluded_edge_Ah"))
    require(last is not None and expected is None and tuple(stored) == (attained,excluded)
            and result["unresolved_stop"] == (last == "unresolved"), "complete inverse bracket")
    return {"attained_Ah": attained, "excluded_Ah": excluded, "unresolved": last == "unresolved"}


def audit(plan, affine, context, source, archived, previous, marker, result):
    require(all(result[k] == v for k,v in marker.items())
            and set(result["windows"]) == set(affine["response_windows"]), "registered frozen study and windows")
    limit, cut = map(Q, (plan["maximum_shift_Ah"], plan["maximum_error_V"]))
    families = plan["families"]
    require(set(result["cell_1_zero_gain"]) == set(families), "complete zero-gain families")
    zero = {}
    pulse = {}
    counts = Counter()
    for window, anchors, roles in inputs(affine,context,source,archived,literal_curves):
        cards = result["windows"][window]
        cells = list(map(str,affine["cells"]))
        require(set(cards) == set(cells), "complete cell roster")
        for cell, role in zip(cells,roles,strict=True):
            entry = cards[cell]
            old = previous["windows"][window][cell]
            if cell not in plan["cells_requiring_inverse_search"]:
                v = Q(old["fixed_zero_gain_V"])
                bounds = list(map(Q,old["cases"]["all_shifts"]["minimum_V"]))
                require(max(v,bounds[1]) <= cut and Q(entry["zero_error_V"]) == v
                        and list(map(Q,entry["pulse_error_V"])) == bounds
                        and list(map(Q,entry["full_shift_Ah"])) == [-limit,limit], "inherited full-domain witness")
                counts["inherited_full_strips"] += 1
                continue
            require(set(entry["pulse"]) == set(families), "complete fitted pulse families")
            pulse[window] = {f: check_search(plan, anchors, role, f, entry["pulse"][f], True, counts)
                             for f in families}
            if not zero:
                zero = {f: check_search(plan, anchors, role, f, result["cell_1_zero_gain"][f], False, counts)
                        for f in families}
    return {"status": "PASS", "zero_gain": zero, "fitted_gain": pulse, **counts}
