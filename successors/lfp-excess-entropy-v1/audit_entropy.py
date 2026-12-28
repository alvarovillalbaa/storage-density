"""Independently verify the exclusion and continuous closure evidence."""

from fractions import Fraction as Q
from itertools import groupby

from audit_temperature import coefficients, contain, cover, range_from_products
from study import Interval as I, need


def all_positive(proof, polynomial, domain, plan):
    signed = cover(plan, polynomial, domain, proof)
    return not proof["pending"] and all(sign == 1 for sign, _ in signed)


def audit_exclusion(plan, ref, t0, excess, gaps, previous, row):
    left = gaps["left"]
    right = gaps["right"]
    x = sum(map(Q, previous["gaps"]["left"]["maximum_x"]))/2
    need(Q(row["left_witness_x"]) == x and left[0][0] < x < left[1][1] < right[0][0], "exclusion witness order")
    limits = plan["source"]["apex_temperature_C"]
    min_right = Q(limits["right"][0])-ref
    max_left = Q(limits["left"][1])-ref
    q = (t0*range_from_products(excess, (x, x)).lo/max_left-1)/(x-x*x)
    need(q == Q(row["lower_bound_on_a_plus_b_x"]), "necessary curvature inequality on Li-poor branch")
    test = [-I(t0)*value for value in excess]
    for k, v in enumerate((min_right, q*min_right, -q*min_right)):
        test[k] += I(v)
    proven = all_positive(row["right_temperature_curvature_cover"], test, (right[0][0], right[1][1]), plan)
    need(row["status"] == ("excluded" if proven else "unresolved"), "all Li-rich curvatures at its earliest closure target")
    return proven


def audit_gap(plan, ref, t0, excess, rate, pair, side, row):
    stationary = [I(0) for _ in range(len(excess)+len(rate)-2)]
    for i, n in enumerate(excess):
        for j, w in enumerate(rate):
            if i != j:
                stationary[i+j-1] += n*w*I(i-j)
    span = pair[0][0], pair[1][1]
    certificate = row["stationary_cover"]
    checked = cover(plan, stationary, span, certificate)
    if certificate["pending"]:
        need(row["status"] == "stationary_cover_unresolved", "unresolved stationary cover preserved")
        return {"status": row["status"]}
    extrema = [(span[0], span[0])]
    for sign, group in groupby(checked, key=lambda cell: cell[0]):
        if sign == 0:
            points = [interval for _, interval in group]
            extrema.append((points[0][0], points[-1][1]))
    extrema.append((span[1], span[1]))
    ranges = []
    for location, record in zip(extrema, row["candidates"], strict=True):
        need(tuple(map(Q, record["composition"])) == location, "all endpoints and stationary components")
        x = sum(location)/2
        low = I(ref)+I(t0)*range_from_products(excess, (x, x))/range_from_products(rate, (x, x))
        high = I(ref)+I(t0)*range_from_products(excess, location)/range_from_products(rate, location)
        ranges.append(contain(record["closure_C"], I(low.lo, high.hi)))
    winner = max(range(len(ranges)), key=lambda i: ranges[i][0])
    lo, hi = ranges[winner]
    a, b = extrema[winner]
    derivative = [I(i)*stationary[i] for i in range(1, len(stationary))]
    change = range_from_products(derivative, (a, b))
    separation = lo > max(v[1] for i, v in enumerate(ranges) if i != winner)
    certified = separation and pair[0][1] < a < b < pair[1][0] and change.hi < 0 and lo > ref
    if not certified:
        need(row["status"] == "maximum_unresolved", "unresolved maximum preserved")
        return {"status": row["status"], "candidates": len(ranges)}
    need(row["status"] == "closure_certified" and tuple(map(Q, row["closure_C"])) == (lo, hi)
         and tuple(map(Q, row["composition"])) == (a, b), "global and unique max")
    contain(row["stationary_derivative"], change)
    t0_fig, t1_fig = map(Q, plan["source"]["apex_temperature_C"][side])
    x0_fig, x1_fig = map(Q, plan["source"]["apex_composition"][side])
    need(row["temperature_inside_reading"] == (t0_fig <= lo and hi <= t1_fig)
         and row["composition_intersects_reading"] == (a <= x1_fig and x0_fig <= b), "separate composition and temperature comparisons")
    return {"status": row["status"], "candidates": len(ranges), "stationary_cells": len(checked)}


def audit(plan, ref, t0, fits, previous, result, marker):
    need(all(result[k] == v for k, v in marker.items()) and set(result["fits"]) == set(fits), "frozen study identity")
    details = {}
    for name, fit in fits.items():
        excess = coefficients(fit)
        excess[0] -= I(1)
        a, b, c, d = fit["contacts"]
        gaps = {"left": (a, b), "right": (c, d)}
        row = result["fits"][name]
        excluded = audit_exclusion(plan, ref, t0, excess, gaps, previous["fits"][name], row["quadratic_and_nonnegative_slope"])
        cubic = row["cubic"]
        need(cubic["coefficients"] is not None, "check a finite proposed correction")
        a, b = map(Q, cubic["coefficients"])
        rate = list(map(I, (1, a, b-a, -b)))
        warmed = all_positive(cubic["warming_cover"], rate, (Q(0), Q(1)), plan)
        need(cubic["status"] == ("warming_certified" if warmed else "warming_unresolved"), "strict convexification on warming")
        details[name] = {"nonnegative_slope_excluded": excluded, "positive_warming": warmed}
        if warmed:
            need(set(cubic["gaps"]) == set(gaps), "both gaps audited")
            details[name]["gaps"] = {key: audit_gap(plan, ref, t0, excess, rate, pair, key, cubic["gaps"][key])
                                       for key, pair in gaps.items()}
    return {"status": "PASS", "fits": details}
