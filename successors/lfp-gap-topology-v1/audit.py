"""Recheck the phase-gap study with Decimal logs and rational determinants."""

from decimal import Decimal, localcontext
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations
from math import prod

from study import Interval, need


@lru_cache(maxsize=8192)
def ln(x):
    with localcontext() as ctx:
        ctx.prec = 48
        value = (Decimal(x.numerator)/Decimal(x.denominator)).ln()
    centre, error = Q(value), Q(1, 10**42)
    return Interval(centre-error, centre+error)


def dd2(a, b, reflect=False):
    delta = Interval(b-a)
    if reflect:
        derivative_a = -ln(1-a)-Interval(1)
        change = Interval(1-b)*ln(1-b)-Interval(1-a)*ln(1-a)
    else:
        derivative_a = ln(a)+Interval(1)
        change = Interval(b)*ln(b)-Interval(a)*ln(a)
    return (change/delta-derivative_a)/delta


def dd3(a, b):
    def s(x):
        return Interval(x)*ln(x)+Interval(1-x)*ln(1-x)

    h = Interval(b-a)
    derivative_sum = ln(a)+ln(b)-ln(1-a)-ln(1-b)
    return (derivative_sum-Interval(2)*(s(b)-s(a))/h)/(h*h)


def differences(cell, i):
    (l0, l1), (r0, r1) = cell[i:i+2]
    return (Interval(dd2(l1, r1).lo+dd2(l0, r0, True).lo,
                     dd2(l0, r0).hi+dd2(l1, r1, True).hi),
            Interval(dd3(l0, r0).lo, dd3(l1, r1).hi))


def necessary(cell):
    a, b, c, d = [Interval(*r) for r in cell]
    u, v = differences(cell, 0)
    w, z = differences(cell, 2)
    c4 = (v-z)/(Interval(2)*(c+d-a-b))
    c3 = -v-Interval(2)*(a+b)*c4
    return u-w-c3*(Interval(2)*(c-a)+d-b)-c4*(
        Interval(3)*(c*c-a*a)+Interval(2)*(c*d-a*b)+d*d-b*b)


def enclosed(record, certified):
    lo, hi = map(Q, record)
    need(lo <= certified.lo <= certified.hi <= hi, "independent interval contained in saved band")


def determinant(matrix):
    n = len(matrix)
    value = Q(0)
    for cols in permutations(range(n)):
        inversions = sum(cols[i] > cols[j] for i in range(n) for j in range(i+1, n))
        value += (-1)**inversions * prod(matrix[row][col] for row, col in enumerate(cols))
    return value


def audit_fit(cell, record):
    a, b, c, d = [r[0] for r in cell]
    matrix, target = [], []
    for i, (start, stop) in enumerate(((a, b), (c, d))):
        h = stop-start
        derivative_difference = [exponent*(stop**(exponent-1)-start**(exponent-1))
                                 for exponent in range(2, 6)]
        residual_a = [(stop**exponent-start**exponent)/h-exponent*start**(exponent-1)
                      for exponent in range(2, 6)]
        matrix.extend((residual_a, derivative_difference))
        second, third = differences(cell, 2*i)
        target.extend((-Interval(h)*second, -Interval(2*h)*second-Interval(h*h)*third))
    norm = determinant(matrix)
    need(norm != 0, "unique nominal quintic common-tangent solution")
    coeffs = []
    for col in range(4):
        value = Interval(0)
        for i in range(4):
            minor = [row[:col]+row[col+1:] for j, row in enumerate(matrix) if j != i]
            value += Interval((-1)**(col+i)*determinant(minor)/norm)*target[i]
        enclosed(record["coefficients_p2_through_p5"][col], value)
        coeffs.append(value)
    positions = [a, (a+b)/2, b, c, (c+d)/2, d]
    need(list(map(Q, record["curvature_points"])) == positions, "curvature roster")
    signs = []
    for x, row in zip(positions, record["curvature_intervals"], strict=True):
        value = Interval(1/(x*(1-x)))
        for k, coeff in enumerate(coeffs, 2):
            value += Interval(k*(k-1)*x**(k-2))*coeff
        # Audit enclosures can be wider because they use different constraint rows.
        lo, hi = map(Q, row)
        need(max(lo, value.lo) <= min(hi, value.hi), "independent curvature overlap")
        signs.append(1 if lo > 0 and value.lo > 0 else -1 if hi < 0 and value.hi < 0 else 0)
    need(record["global_two_gap_envelope"] == (signs == [1, -1, 1, 1, -1, 1]),
         "independent signs decide global support")
    return signs


def audit(plan, result):
    points = tuple(map(Q, plan["nominal_x"]))
    exact = tuple((x, x) for x in points)
    enclosed(result["quartic_nominal_residual"], necessary(exact))
    checked = {}
    need(set(result["quartic_screens"]) == set(plan["composition_tolerances"]), "complete tolerance roster")
    for tol, screen in result["quartic_screens"].items():
        outer = tuple((x-Q(tol), x+Q(tol)) for x in points)
        leaves, pending = screen["leaves"], set(screen["pending"])
        need(pending.isdisjoint(leaves), "finished and pending leaves are disjoint")
        remaining = set(leaves) | pending
        prefixes = {node[:i] for node in remaining for i in range(len(node))}
        need(not remaining.intersection(prefixes) and "" in remaining | prefixes, "binary partition")
        need(len(prefixes)+len(leaves) == screen["visited"], "visited box account")
        need(screen["visited"] <= plan["maximum_boxes_per_tolerance"], "registered search budget")
        for prefix in prefixes:
            need(all(prefix + bit in prefixes | remaining for bit in "01"), "full binary cover")
        covered = 0
        for node, certificate in leaves.items():
            box = list(outer)
            for bit in node:
                axis = max(range(4), key=lambda k: box[k][1]-box[k][0])
                lo, hi = box[axis]
                mid = (lo+hi)/2
                box[axis] = (lo, mid) if bit == "0" else (mid, hi)
            band = necessary(tuple(box))
            enclosed(certificate, band)
            lo, hi = map(Q, certificate)
            if lo > 0 or hi < 0:
                covered += 1
            else:
                need(len(node) == plan["maximum_box_depth"], "terminal unresolved cell")
        unresolved = len(remaining)-covered
        need(unresolved == screen["unresolved"] and (screen["status"] == "excluded") == (unresolved == 0),
             "whole-box exclusion verdict")
        checked[tol] = {"excluded_leaves": covered, "unresolved_leaves": unresolved}
    signs = audit_fit(exact, result["quintic_nominal"])
    need(result["cubic_class_two_gap_impossible"], "cubic curvature root bound")
    return {"status": "PASS", "quartic_boxes": checked, "quintic_curvature_signs": signs}
