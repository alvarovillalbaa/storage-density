"""Verify a pair witness and an all-grid exclusion for each gain bound."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product

from audit_calorimetry import bernstein
from audit_refined_gain import checked_curves
from run_composition import need


def evaluated(coef, x):
    a = b = Q(0)
    for lo, hi in reversed(coef):
        a, b = lo + x * a, hi + x * b
    return a, b


def values(poly, deriv, a, b):
    l, r = evaluated(poly, a), evaluated(poly, b)
    minimum = min(l[0], r[0]), min(l[1], r[1])
    if a == b or evaluated(deriv, a)[1] <= 0:
        return minimum, l
    if evaluated(deriv, b)[0] >= 0:
        return minimum, r

    left, right = a, b
    for _ in range(32):
        t = (right + left) / 2
        dlo, dhi = evaluated(deriv, t)
        if dlo + dhi > 0:
            left = t
        else:
            right = t
    t = (right + left) / 2
    mt, Mt = evaluated(poly, t)
    dlo, dhi = evaluated(deriv, t)
    # Any member of the concave family lies below its tangent through t.
    peak_upper = Mt + max(Q(0), dlo * (a - t), dhi * (b - t))
    return minimum, (max(l[0], r[0], mt), peak_upper)


def band(heat, x, y, common, independent, inner, gain):
    _, first_max = heat(x + common - independent, x + common + independent)
    second_min, _ = heat(y + common - independent, y + common + independent)
    first_min, _ = heat(x - common - independent, x - common + independent)
    _, second_max = heat(y - common - independent, y - common + independent)
    low = second_min[inner] - first_max[1 - inner]
    high = second_max[1 - inner] - first_min[inner]
    need(low <= high, "verified differential interval is nonempty")
    readings = [heat * g for heat, g in product((low, high), (1 - gain, 1 + gain))]
    return min(readings), max(readings)


def audit(plan, old, pair, factor, delta, fit, laws, source, refined, parents, saved, marker):
    fits, _ = checked_curves(pair, factor, delta, fit, laws, source, refined["inputs"])
    need(all(saved[k] == v for k, v in marker.items()), "correct composition study identity")
    radius = Q(plan["total_composition_halfwidth"])
    error = Q(plan["independent_heat_error_per_read_J_mol"])
    cutoff = 4 * error
    a, b = map(Q, pair["nominal_composition_domain"])
    step = Q(old["nominal_composition_step"])
    xs = sorted({a + index * step for index in range(int((b - a) / step) + 1)}
                | set(map(Q, old["supplementary_compositions"])))
    need(xs == list(map(Q, parents["nominal_compositions"])) and len(xs) == saved["grid_points"],
         "independently reconstructed augmented grid")
    spacing = Q(pair["minimum_nominal_pair_spacing"])
    pairs = [(x, y) for x in xs for y in xs if y - x >= spacing]
    need(spacing > 2 * radius and len(pairs) == saved["pairs_evaluated_per_allocation"]
         == parents["grid_optima"][old["gain_halfwidths"][0]]["2"]["designs"], "every original pair and preserved ordering")
    target, alternatives = pair["target_law"], pair["alternative_laws"]
    curves = {}
    for law, (coeff, uncertainty) in fits.items():
        poly = list(coeff)
        poly[1] = (poly[1][0] - uncertainty, poly[1][1] + uncertainty)
        curvature = [tuple(k * (k - 1) * x for x in row) for k, row in enumerate(poly) if k > 1]
        contacts = [[Q(v) for v in x] for x in refined["inputs"][law]["contacts"]]
        need(contacts[0][1] < a - radius < b + radius < contacts[1][0]
             and bernstein(curvature, a - radius, b + radius)[1] < 0, "verified common-domain concavity")
        curves[law] = (poly, [tuple(k * x for x in row) for k, row in enumerate(poly) if k])

    @lru_cache(maxsize=4096)
    def heat(law, x, y):
        return values(*curves[law], x, y)

    need(set(saved["allocation"]) == set(plan["common_fractions"]), "all registered error allocations")
    for fraction, row in saved["allocation"].items():
        c, r = Q(row["common_halfwidth"]), Q(row["independent_halfwidth"])
        need(0 <= c <= radius and c == radius * Q(fraction) and c + r == radius, "verified allocated halfwidths")
        lo, hi = map(Q, row["best_gain_halfwidth_supremum"])
        scale = plan["gain_bracket_units_per_one"]
        need(0 <= lo < hi < 1 and hi - lo <= Q(2, scale)
             and all((v * scale).denominator == 1 for v in (lo, hi)), "ordered narrow outward gain bracket")

        def intervals(x, y, inside, gain):
            return {law: band(lambda a, b: heat(law, a, b), x, y, c, r, inside, gain) for law in fits}

        witness = tuple(map(Q, row["lower_bound_pair"]))
        need(witness in pairs, "registered gain witness")
        outer = intervals(*witness, False, lo)
        A, B = outer[target]
        lower = min(max(Q(0), a - B, A - b) for a, b in (outer[k] for k in alternatives))
        claimed = Q(row["witness_guaranteed_differential_gap_J_mol"])
        need(lower >= claimed >= cutoff, "independent proposed pair supports lower gain bound")
        for x, y in pairs:
            inner = intervals(x, y, True, hi)
            a, b = inner[target]
            need(any(c - b <= cutoff and a - d <= cutoff for c, d in (inner[k] for k in alternatives)),
                 "independent all-grid exclusion at claimed upper gain")
    independent = saved["allocation"]["0"]["best_gain_halfwidth_supremum"]
    need(Q("0.06") <= Q(independent[0]) <= Q(independent[1]) <= Q("0.0625"),
         "independent error control agrees with earlier gain thresholds")
    return {"status": "PASS", "laws": len(fits), "lower_bound_witnesses": len(saved["allocation"]),
            "grid_upper_checks": len(pairs) * len(saved["allocation"])}
