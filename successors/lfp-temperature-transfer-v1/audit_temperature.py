"""Verify the closure certificates using endpoint-product Bernstein weights."""

from fractions import Fraction as Q
from itertools import groupby
from math import comb

from study import Interval as I, need


def range_from_products(poly, domain):
    a,b = domain
    degree = len(poly)-1
    lower,upper = [],[]
    for i in range(degree+1):
        coeff = I(0)
        for j,c in enumerate(poly):
            weight = sum(Q(comb(i,k)*comb(degree-i,j-k),comb(degree,j))*b**k*a**(j-k)
                         for k in range(max(0,j-degree+i),min(i,j)+1))
            coeff += I(weight)*c
        lower.append(coeff.lo)
        upper.append(coeff.hi)
    return I(min(lower),max(upper))


def coefficients(fit):
    p = [I(0),I(0),*(I(*span) for span in fit["coefficients"])]
    padded = [*p,I(0)]
    return [I(k*(k-1))*padded[k]-I((k+1)*k)*padded[k+1] for k in range(len(p))]


def contain(saved, band):
    low,high = map(Q,saved)
    need(low <= band.lo <= band.hi <= high, "independent rational enclosure")
    return low,high


def cover(plan, poly, outer, saved):
    leaves = saved["leaves"]
    pending = set(saved["pending"])
    need(len(pending) == len(saved["pending"]) and pending.isdisjoint(leaves), "finished and pending intervals")
    terminal = set(leaves) | pending
    prefixes = {tag[:i] for tag in terminal for i in range(len(tag))}
    tree = terminal | prefixes
    need("" in tree and prefixes.isdisjoint(terminal)
         and all(p+"0" in tree and p+"1" in tree for p in prefixes), "complete binary interval partition")
    need(saved["visited"] == len(prefixes)+len(leaves) <= plan["maximum_visited_cells_per_gap"], "bounded stage")
    spans = []
    for tag, record in sorted(leaves.items()):
        need(set(tag) <= {"0","1"} and len(tag) <= plan["maximum_cover_depth"], "valid dyadic name")
        n = 2**len(tag)
        idx = int(tag,2) if tag else 0
        a,b = outer
        h = (b-a)/n
        bounds = a+idx*h,a+(idx+1)*h
        band = range_from_products(poly,bounds)
        lo,hi = contain(record["derivative"],band)
        sign = 1 if lo > 0 else -1 if hi < 0 else 0
        need(record["sign"] == sign, "derivative sign in each interval")
        need(sign or h <= Q(plan["maximum_composition_cell_width"])
             or len(tag) == plan["maximum_cover_depth"], "resolved sign or registered leaf size")
        spans.append((sign,bounds))
    return spans


def match(saved, exact):
    need(tuple(map(Q,saved)) == exact.bounds(), "derived exact interval")


def audit_gap(plan, poly, pair, side, row):
    # Differentiate using original polynomial orders to index both derivatives.
    first = [I(k)*poly[k] for k in range(1,len(poly))]
    second = [I(k*(k-1))*poly[k] for k in range(2,len(poly))]
    lo,hi = pair
    spans = cover(plan,first,(lo[0],hi[1]),row["derivative_cover"])
    pattern = [k for k,_ in groupby(sign for sign,_ in spans)]
    need(pattern == row["ordered_signs"], "ordered derivative signs")
    if row["derivative_cover"]["pending"] or pattern != [1,0,-1]:
        need(row["status"] == "derivative_unresolved", "retained derivative failure")
        return {"status": row["status"],"cover_cells": len(spans)}
    middle = [span for sign,span in spans if not sign]
    root = middle[0][0],middle[-1][1]
    need(tuple(map(Q,row["maximum_x"])) == root, "complete possible root enclosure")
    _, concavity = contain(row["maximum_second_derivative"],range_from_products(second,root))
    if not (lo[1] < root[0] < root[1] < hi[0] and concavity < 0):
        need(row["status"] == "maximum_unresolved", "retained inconclusive maximum")
        return {"status": row["status"],"cover_cells": len(spans)}
    need(row["status"] == "closure_certified", "unique interior maximum")
    midpoint = sum(root)/2
    low_B = range_from_products(poly,(midpoint,midpoint)).lo
    high_B = range_from_products(poly,root).hi
    limit = I(*row["maximum_B"])
    need(limit.lo <= low_B <= high_B <= limit.hi and limit.lo > 1, "closure bound above the reference temperature")
    ref = Q(plan["reference_temperature_C"])
    pos = Q(plan["kelvin_offset"])
    T0 = ref+pos
    actual = I(T0*limit.lo-pos,T0*limit.hi-pos)
    benchmark = I(*plan["figure6"]["apex_C"][side])
    match(row["closure_C"],actual)
    match(row["figure6_apex_C"],benchmark)
    match(row["closure_minus_apex_C"],I(actual.lo-benchmark.hi,actual.hi-benchmark.lo))
    need(row["figure6_intersection"] == (max(actual.lo,benchmark.lo) <= min(actual.hi,benchmark.hi)),
         "independent graphical comparison")
    match(row["required_warming_slope"],
          I((actual.lo-ref)/(benchmark.hi-ref),(actual.hi-ref)/(benchmark.lo-ref)))
    return {"status": row["status"],"cover_cells": len(spans),"figure6_intersection": row["figure6_intersection"]}


def audit(plan, fits, result, marker):
    need(all(result[k] == v for k,v in marker.items()) and set(result["fits"]) == set(fits), "frozen study identity")
    audited = {}
    for name, fit in fits.items():
        row = result["fits"][name]
        poly = coefficients(fit)
        a,b,c,d = fit["contacts"]
        gaps = row["gaps"]
        need(set(gaps) == {"left","right"}, "both frozen gaps")
        sides = {side:audit_gap(plan,poly,pair,side,gaps[side])
                 for side,pair in (("left",(a,b)),("right",(c,d)))}
        compatible = None
        if all(s["status"] == "closure_certified" for s in sides.values()):
            bands = [I(*g["required_warming_slope"]) for g in gaps.values()]
            compatible = max(v.lo for v in bands) <= min(v.hi for v in bands)
        need(compatible == row["required_common_slope_intersection"], "common warming-rate compatibility")
        audited[name] = sides | {"common_rate_intersection": compatible}
    return {"status": "PASS","fits": audited}
