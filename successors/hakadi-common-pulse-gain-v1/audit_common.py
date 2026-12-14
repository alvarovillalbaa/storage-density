"""Reconstruct source contrasts and verify the full two-shift certificate."""

from fractions import Fraction as Q
from functools import cache
from itertools import accumulate, pairwise

from audit_affine import contrast_lines, independent_differences
from audit_pulse import SCALE, TICK_CHARGE, extrema, linear, read_pulses
from run_pulse import encoded, prior, require


def rectangle(path, radius):
    box = [(-radius, radius), (-radius, radius)]
    for level, branch in enumerate(path):
        require(branch in "01", "binary partition path")
        axis = level % 2
        low, high = box[axis]
        center = (low+high)/2
        box[axis] = ((low, center), (center, high))[int(branch)]
    return box


def check_cover(plan, radius, cover, local, ceilings):
    budget = plan["maximum_splits_per_window"]
    paths = sorted(leaf["path"] for leaf in cover)
    require(1 <= len(paths) <= budget+1 and all(len(p) <= budget for p in paths)
            and all(not b.startswith(a) for a, b in pairwise(paths))
            and sum(Q(1, 2**len(p)) for p in paths) == 1, "disjoint complete dyadic shift cover")
    lows = []
    for leaf in cover:
        lines = {(0,): (Q(0), Q(0))}
        for index, (a, b) in enumerate(rectangle(leaf["path"], radius)):
            lines.update({(index+1, *k): (c-ceilings[index], m) for k, (c, m) in local(index, a, b).items()})
        lower, gain = Q(leaf["lower_V"]), Q(leaf["relaxed_gain"])
        dual = [(tuple(key), Q(weight)) for key, weight in leaf["dual"]]
        require(gain >= 0 and lower == max(c+m*gain for c, m in lines.values()),
                "attainment on independently reconstructed cover")
        require(1 <= len(dual) <= 2 and sum(w for _, w in dual) == 1
                and all(k in lines and w > 0 for k, w in dual), "convex dual weights")
        intercept = sum(w*lines[k][0] for k, w in dual)
        slope = sum(w*lines[k][1] for k, w in dual)
        require(intercept == lower and slope >= 0 and slope*gain == 0,
                "certified lower bound for all nonnegative gains")
        lows.append(lower)
    return min(lows)


def direct_residual(witness, radius, anchors, ratios, traces):
    gain, shift, offset, slope = [Q(witness[k]) for k in ("gain", "shift_Ah", "offset_V", "slope_V_per_Ah")]
    require(abs(shift) <= radius and gain >= 0, "feasible common witness parameters")
    a, b = traces
    residuals = []
    for q, ratio in zip(anchors, ratios, strict=True):
        x = q+shift
        va, vb = linear(a[0], a[1], x), linear(b[0], b[1], x)
        ia, ib = linear(a[0], a[2], x), linear(b[0], b[2], x)
        residuals.append(va-vb-gain*ratio*(ib-ia)-offset-slope*(q-anchors[0]))
    maximum = max(map(abs, residuals))
    require(list(map(Q, witness["residuals_V"])) == residuals
            and Q(witness["maximum_residual_V"]) == maximum, "same literal anchor residuals")
    return gain, maximum


def audit(plan, affine, context, source, study, marker):
    pulse_plan, archives, static, roles = context
    anchors = list(map(Q, affine["anchors_Ah"]))
    radius = Q(affine["shared_shift_radius_Ah"])
    cells = list(map(str, affine["cells"]))
    windows = affine["response_windows"]
    require(all(study[k] == v for k, v in marker.items())
            and study["windows"].keys() == set(windows), "complete frozen window roster")
    raw = prior.points(static, roles)
    indexed = {}
    for role in roles:
        rows = raw[role["name"]]
        increments = ((t1-t0)*(i1+i0) for (t0, _, i0), (t1, _, i1) in pairwise(rows))
        charge = [Q(tick, TICK_CHARGE) for tick in accumulate(increments, initial=0)]
        indexed[role["cell"], role["label_rate_C"]] = charge, [Q(v, SCALE) for _, v, _ in rows], [Q(i, SCALE) for _, _, i in rows]
    traces = [(indexed[cell, 1], indexed[cell, 2]) for cell in affine["cells"]]
    diffs = [list(independent_differences(pair, anchors, radius)) for pair in traces]
    pulses = [read_pulses(archives[cell], pulse_plan)[1] for cell in affine["cells"]]
    outcomes = {}
    for window in windows:
        fit = study["windows"][window]
        old = [source["cells"][cell]["windows"][window] for cell in cells]
        baselines = [list(map(Q, item["free_nonnegative"]["minimum_residual_V"])) for item in old]
        ratios = [[linear([p["charge_Ah"][affine["pulse_charge_model"]] for p in records],
                          [p["response"][window]["resistance_ohm"] for p in records], q)
                   for q in anchors] for records in pulses]
        require(all(r == list(map(Q, item["anchor_response_ohm"])) and min(r) > 0
                    for r, item in zip(ratios, old, strict=True)), "same positive measured pulse profile")

        @cache
        def local(index, low, high):
            volt, pulse = [], []
            for q, ratio, (knots, dv, di) in zip(anchors, ratios[index], diffs[index], strict=True):
                volt.append(extrema((knots, dv), q+low, q+high))
                a, b = extrema((knots, di), q+low, q+high)
                pulse.append((ratio*a, ratio*b))
            return contrast_lines(anchors, volt, pulse)

        lower = check_cover(plan, radius, fit["cover"], local, [b[1] for b in baselines])
        require(fit["witnesses"].keys() == set(cells), "both specimens have witnesses")
        gains, residuals = zip(*(direct_residual(fit["witnesses"][cell], radius, anchors, ratio, trace)
                                  for cell, ratio, trace in zip(cells, ratios, traces, strict=True)), strict=True)
        upper = max(Q(0), *(r-b[1] for r, b in zip(residuals, baselines, strict=True)))
        regret = max(Q(0), *(r-b[0] for r, b in zip(residuals, baselines, strict=True)))
        met = upper-lower <= Q(plan["width_target_V"])
        within = max(residuals) <= Q(affine["comparison_residual_V"])
        require(len(set(gains)) == 1 and 0 <= lower <= upper <= regret
                and encoded(fit["archived_separate_bounds_V"]) == encoded(baselines)
                and list(map(Q, fit["minimum_extra_over_archived_fits_V"])) == [lower, upper]
                and list(map(Q, fit["minimum_extra_over_exact_separate_optima_V"])) == [lower, regret]
                and fit["witness_clears_comparison_ceiling"] == within and fit["width_target_met"] == met
                and (met or len(fit["cover"]) == plan["maximum_splits_per_window"]+1),
                "global common-gain bounds and complete budget accounting")
        outcomes[window] = {"minimum_extra_over_exact_separate_optima_V": [lower, regret],
                            "minimum_extra_over_archived_fits_V": [lower, upper],
                            "witness_clears_comparison_ceiling": within, "width_target_met": met,
                            "rectangles_verified": len(fit["cover"]), "literal_residuals_verified": len(cells)*len(anchors)}
    return {"status": "PASS", "outcomes": outcomes}
