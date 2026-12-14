"""Enclose both contacts of the graphical 300 °C comparison isotherm."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import groupby

import run_temperature as prior
from study import Interval as I, need


def logarithm(terms, places):
    def series(x):
        z = (x-1)/(x+1)
        squared = z*z
        power, partial = z, Q(0)
        for i in range(terms):
            partial += 2*power/(2*i+1)
            power *= squared
        tail = 2*abs(power)/((2*terms+1)*(1-squared))
        return I(partial-tail, partial+tail)

    log_two = series(Q(2))
    d = 10**places

    @lru_cache(maxsize=256)
    def ln(x):
        need(0 < x <= 1, "positive unit log domain")
        powers = 0
        while x < Q(1, 2):
            x *= 2
            powers += 1
        bound = series(x)-I(powers)*log_two
        return I(Q((bound.lo*d).__floor__(), d), Q((bound.hi*d).__ceil__(), d))

    return ln


def point_slope(ln, normalized_temperature, derivative, x):
    return I(normalized_temperature)*(ln(x)-ln(1-x))+prior.enclosure(derivative, x, x)


def point_box(ln, normalized_temperature, derivative, slope, lo, hi, iterations):
    if not (point_slope(ln, normalized_temperature, derivative, lo).hi < slope
            < point_slope(ln, normalized_temperature, derivative, hi).lo):
        return None
    for _ in range(iterations):
        mid = (lo+hi)/2
        bound = point_slope(ln, normalized_temperature, derivative, mid)
        if bound.hi < slope:
            lo = mid
        elif bound.lo > slope:
            hi = mid
        else:
            break
    return lo, hi


def tilted_value(ln, normalized_temperature, excess, slope, low, high):
    x = I(low, high)
    log_x = I(ln(low).lo, ln(high).hi)
    log_vac = I(ln(1-high).lo, ln(1-low).hi)
    return I(normalized_temperature)*(x*log_x+(I(1)-x)*log_vac)+prior.enclosure(excess, low, high)-I(slope)*x


def compare_isotherm(plan, ref, t0, fit, excess, coefficients, rate):
    probe = plan["figure6_holdout"]
    warming = (Q(probe["temperature_C"])-ref)/t0
    p = [I(0), I(0), *(I(*bounds) for bounds in fit["coefficients"])]
    for i, (k, div) in enumerate(zip(coefficients, (2, 6, 12), strict=True), 2):
        p[i] += I(warming*k/div)
    derivative = prior.derivative(p)
    n = len(excess)
    rate = rate + [I(0)]*(n-len(rate))
    curvature = [I(warming)*w-e for w,e in zip(rate, excess, strict=True)]
    certificate = prior.derivative_cover(plan, curvature, (Q(0), Q(1)))
    outcome = {"curvature_cover": certificate, "status": "curvature_unresolved"}
    groups = [(sign, list(rows)) for sign,rows in groupby(sorted(certificate["leaves"]),
                                                        key=lambda tag: certificate["leaves"][tag]["sign"])]
    if certificate["pending"] or [sign for sign,_ in groups] != [1,0,-1,0,1]:
        return outcome
    bands = []
    for sign, group in groups:
        if sign == 0:
            domain = prior.cell_range((Q(0), Q(1)), group[0])[0], prior.cell_range((Q(0), Q(1)), group[-1])[1]
            bands.append(domain)
    first, second = [prior.enclosure(prior.derivative(curvature), *r) for r in bands]
    if not (first.hi < 0 < second.lo):
        return outcome
    outcome.update({"status": "tangent_unresolved", "curvature_roots": bands})
    left, right = [tuple(map(Q, record)) for record in probe["convex_search_domains"]]
    if not (0 < left[0] < left[1] < bands[0][0] < bands[1][1] < right[0] < right[1] < 1):
        return outcome
    ln = logarithm(probe["log_series_terms"], probe["log_decimal_places"])
    rows = []
    for slope in map(Q, probe["test_tangent_slopes"]):
        roots = [point_box(ln, 1+warming, derivative, slope, *domain, probe["slope_root_bisections"])
                 for domain in (left, right)]
        if None in roots:
            return outcome | {"test_slopes": rows}
        f_left, f_right = [tilted_value(ln, 1+warming, p, slope, *span) for span in roots]
        rows.append({"slope": slope, "outer_stationary_points": roots, "tilted_right_minus_left": (f_right-f_left).bounds()})
    outcome["test_slopes"] = rows
    lo, hi = rows
    if not (lo["slope"] < hi["slope"] and lo["tilted_right_minus_left"][0] > 0 > hi["tilted_right_minus_left"][1]):
        return outcome
    contacts = [(a[0], b[1]) for a,b in zip(lo["outer_stationary_points"], hi["outer_stationary_points"], strict=True)]
    agreement = [max(a, Q(c)) <= min(b, Q(d)) for (a,b),(c,d) in zip(contacts, probe["li_poor_contacts"], strict=True)]
    return outcome | {"status": "tangent_certified", "coexistence_contacts": contacts, "intersects_figure6": agreement}
