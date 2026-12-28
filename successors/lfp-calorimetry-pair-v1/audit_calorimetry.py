"""Audit the full composition cover and separately reconstruct heat bounds."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb

from audit_quartic_entropy import decimal_log
from study import Interval as I, need


def refined_contacts(case, factor, normalized, saved):
    originals = [tuple(map(Q,r)) for r in case["coexistence_contacts"]]
    old_tilts = [Q(t["slope"]) for t in case["trial_slopes"]]
    bends = [tuple(map(Q,x)) for x in case["curvature_roots"]]
    derivative = [tuple(k*v for v in x) for k,x in enumerate(normalized) if k]

    def slope(x):
        return I(factor)*(decimal_log(x)-decimal_log(1-x))+I(*bernstein(derivative,x,x))

    def tilted(a,b,t):
        x = I(a,b)
        log_li = I(decimal_log(a).lo,decimal_log(b).hi)
        log_empty = I(decimal_log(1-b).lo,decimal_log(1-a).hi)
        return I(factor)*(x*log_li+(I(1)-x)*log_empty)+I(*bernstein(normalized,a,b))-I(t)*x

    trials = saved["refined_tangent"]
    lo_t,hi_t = [Q(t["slope"]) for t in trials]
    need(old_tilts[0] <= lo_t < hi_t <= old_tilts[1], "refined slopes stay inside the source bracket")
    tested = []
    for sign, row in zip((1,-1), trials, strict=True):
        t = Q(row["slope"])
        roots = [tuple(map(Q,x)) for x in row["roots"]]
        for (a,b),(outer_lo,outer_hi) in zip(roots, originals, strict=True):
            need(outer_lo <= a < b <= outer_hi and slope(a).hi < t < slope(b).lo, "stationary roots in the audited basins")
        need(roots[0][1] < bends[0][0] and bends[1][1] < roots[1][0], "strictly convex outer roots")
        observed = tilted(*roots[1],t)-tilted(*roots[0],t)
        rec = tuple(map(Q,row["right_minus_left"]))
        need((observed.lo > 0 and rec[0] > 0) if sign > 0 else (observed.hi < 0 and rec[1] < 0),
             "refined tangent endpoints have opposite energy order")
        tested.append(roots)
    return [(lo[0],hi[1]) for lo,hi in zip(*tested,strict=True)]


def reconstructed_inputs(plan, factor, delta, fit, models, result):
    raw = [(Q(0), Q(0)), (Q(0), Q(0)), *[tuple(map(Q, v)) for v in fit["coefficients"]], (Q(0), Q(0))]
    need(set(result) == set(models) == {plan["target_law"], *plan["alternative_laws"]}, "same complete four-law roster")
    polynomials = {}
    for law, value in models.items():
        c = [Q(0), Q(0), *[Q(a)/(j*(j-1)) for j,a in enumerate(value["excess_curvature"], 2)]]
        h = [[factor*(a-d), factor*(b-d)] for (a,b),d in zip(raw,c,strict=True)]
        body = value["300_C_isotherm"]
        need(body["status"] == "tangent_certified", "coexistence certified on the chosen isotherm")
        saved = result[law]
        normalized = [(a+delta*d,b+delta*d) for (a,b),d in zip(raw,c,strict=True)]
        ranges = refined_contacts(body,1+delta,normalized,saved)
        lo,hi = map(Q, plan["nominal_composition_domain"])
        width = max(Q(plan["composition_frontier"]["radius_bounds"][1]), *map(Q,plan["composition_halfwidths"]))
        need(0 <= ranges[0][0] <= ranges[0][1] < lo-width < hi+width < ranges[1][0] <= ranges[1][1] <= 1,
             "every realized pair lies on the certified tie line")

        h2 = [tuple(k*(k-1)*v for v in p) for k,p in enumerate(h) if k >= 2]
        need(bernstein(h2,ranges[0][0],ranges[1][1])[1] < 0, "strict concavity proves monotone chord slope")
        slope = []
        for side in (0,1):
            x,y = (span[1-side] for span in ranges)
            slope.append(sum(pair[side]*(y**k-x**k)/(y-x) for k,pair in enumerate(h[1:],1)))
        need(h == [list(map(Q,v)) for v in saved["enthalpy_power_coefficients_J_mol"]]
             and slope == list(map(Q,saved["enthalpy_slope_J_mol"]))
             and ranges == [tuple(map(Q,v)) for v in saved["contacts"]], "source enthalpy and chord slope independently recovered")
        h[1] = [v-sum(slope)/2 for v in h[1]]
        polynomials[law] = tuple(tuple(p) for p in h), (slope[1]-slope[0])/2
    return polynomials


def bernstein(coefficients,a,b):
    n = len(coefficients)-1
    result = []
    for side in (0,1):
        shifted = [sum(coefficients[j][side]*comb(j,k)*a**(j-k) for j in range(k,n+1))*(b-a)**k for k in range(n+1)]
        column = [sum(shifted[k]*Q(comb(i,k),comb(n,k)) for k in range(i+1)) for i in range(n+1)]
        result.append(min(column) if side == 0 else max(column))
    return result


def decode(path, domain):
    box = [domain,domain]
    for bit in path:
        dx,dy = [hi-lo for lo,hi in box]
        j = int(dx < dy)
        lo,hi = box[j]
        center = (hi+lo)/2
        box[j] = (lo,center) if bit == "0" else (center,hi)
    return box


def score(ranges, target):
    lo,hi = ranges[target]
    return {law:max(0,a-hi,lo-b) for law,(a,b) in ranges.items() if law != target}


def comparison(plan, polynomials, radius, saved, cutoff=None):
    root = tuple(map(Q,plan["nominal_composition_domain"]))
    spacing = Q(plan["minimum_nominal_pair_spacing"])
    target = plan["target_law"]

    @lru_cache(maxsize=16384)
    def heat(law,a,b):
        return bernstein(polynomials[law][0],a,b)

    @lru_cache(maxsize=48)
    def shift(law,r):
        coeff = polynomials[law][0]
        values = []
        for out in range(len(coeff)):
            pieces = [sorted(v*comb(j,out)*r**(j-out) for v in coeff[j]) for j in range(out,len(coeff))]
            values.append(tuple(sum(column) for column in zip(*pieces,strict=True)))
        return values

    @lru_cache(maxsize=16384)
    def across(law, span):
        choices = []
        for da,db in product((-radius,radius),repeat=2):
            delta = [(a-d,b-c) for (a,b),(c,d) in zip(shift(target,da),shift(law,db),strict=True)]
            choices.append(bernstein(delta,*span))
        return choices

    witness = saved["witness"]
    for result in (witness,saved["fixed_reference_pair"]):
        x,y = map(Q,result["composition_pair"])
        need(root[0] <= x < y <= root[1] and y-x >= spacing, "feasible nominal composition pair")
        ranges = {}
        for law in polynomials:
            left,right = heat(law,x-radius,x+radius),heat(law,y-radius,y+radius)
            pad = polynomials[law][1]*(y-x+2*radius)
            ranges[law] = right[0]-left[1]-pad,right[1]-left[0]+pad
        minimum = score(ranges,target)
        need(ranges == {k:tuple(map(Q,v)) for k,v in result["differential_heat_J_mol"].items()}
             and minimum == {k:Q(v) for k,v in result["separation_by_alternative_J_mol"].items()}
             and min(minimum.values()) == Q(result["guaranteed_separation_J_mol"]), "attaining guaranteed separation readback")
    need(list(map(Q,saved["fixed_reference_pair"]["composition_pair"])) == list(map(Q,plan["previous_point_pair"])),
         "same legacy point and fixed comparison composition")
    excluded = saved["spacing_excluded"]
    leaves = saved["terminal_upper_bounds_J_mol"]
    codes = sorted([*leaves,*excluded])
    need(codes and all(set(p) <= {"0","1"} for p in codes)
         and all(not b.startswith(a) for a,b in zip(codes,codes[1:]))
         and sum(Q(1,2**len(p)) for p in codes) == 1, "complete nonoverlapping dyadic cover")
    need(saved["boxes_examined"] == 2*len(codes)-1 <= plan["maximum_examined_boxes"], "registered branch budget")
    for label in excluded:
        x,y = decode(label,root)
        need(y[1]-x[0] < spacing, "excluded rectangle cannot attain the spacing")
    for label, recorded in leaves.items():
        x,y = decode(label,root)
        need(y[1]-x[0] >= spacing, "evaluated rectangle intersects the spacing halfspace")
        upper = []
        for law in plan["alternative_laws"]:
            left,right = across(law,x),across(law,y)
            pad = (polynomials[law][1]+polynomials[target][1])*(max(abs(y[1]-x[0]),abs(y[0]-x[1]))+2*radius)
            positive = min(b-c for _,b in right for c,_ in left)
            negative = min(b-c for _,b in left for c,_ in right)
            upper.append(max(0,positive+pad,negative+pad))
        need(min(upper) == Q(recorded), "exact leaf upper bound on differential separation")
    lower = Q(witness["guaranteed_separation_J_mol"])
    upper = max(map(Q,leaves.values()))
    need(lower <= upper and lower >= Q(saved["fixed_reference_pair"]["guaranteed_separation_J_mol"])
         and [lower,upper] == list(map(Q,saved["separation_optimum_J_mol_bounds"]))
         and [lower/4,upper/4] == list(map(Q,saved["per_read_error_supremum_J_mol_bounds"])),
         "exact global separation and per-read error budget")
    if upper-lower <= Q(plan["separation_tolerance_J_mol"]):
        status = "enclosed"
    elif cutoff is not None and (lower > cutoff or upper <= cutoff):
        status = "decision_proved"
    else:
        status = "budget_limited"
    need(saved["status"] == status, "reproduced proof-gap classification")
    return len(codes)


def audit(plan, factor, delta, fit, laws, saved, marker):
    need(all(saved[k]==v for k,v in marker.items()), "same frozen result marker")
    polynomials = reconstructed_inputs(plan,factor,delta,fit,laws,saved["inputs"])
    need(set(saved["results"]) == set(plan["composition_halfwidths"]), "registered composition allowances")
    leaves = sum(comparison(plan,polynomials,Q(radius),r) for radius,r in saved["results"].items())
    design = plan["composition_frontier"]
    frontier = saved["composition_frontier"]
    step = Q(design["radius_grid_step"])
    start,stop = map(Q,design["radius_bounds"])
    target = 4*Q(design["independent_heat_error_per_read_J_mol"])
    need(Q(frontier["heat_separation_needed_J_mol"]) == target, "exact required heat separation")
    finer = plan | {"separation_tolerance_J_mol":design["separation_tolerance_J_mol"]}
    statuses = {"supported":[], "excluded":[], "unresolved":[]}
    for k,item in frontier["tested"].items():
        radius = Q(k)
        need(start <= radius <= stop and ((radius-start)/step).denominator == 1, "tested composition on the registered grid")
        recorded = item["comparison"]
        leaves += comparison(finer,polynomials,radius,recorded,target)
        lo,hi = map(Q,recorded["separation_optimum_J_mol_bounds"])
        label = "supported" if lo > target else "excluded" if hi <= target else "unresolved"
        need(item["decision"] == label, "same supported or excluded composition radius")
        statuses[label].append(radius)
    lower,upper = map(Q,frontier["supported_and_excluded_radius"])
    need(lower == max(statuses["supported"]) < min(statuses["excluded"]) == upper, "tightest tested monotone composition bracket")
    need(frontier["status"] == ("adjacent_grid" if upper-lower == step else "wider_bracket"), "correct discrete closure status")
    cases = len(saved["results"])+len(frontier["tested"])
    return {"status":"PASS", "laws_checked":len(polynomials), "refined_tangent_endpoints_checked":2*len(polynomials),
            "composition_error_cases_checked":cases, "frontier_cases_checked":len(frontier["tested"]),
            "optimization_leaf_boxes_checked":leaves, "witness_readouts_checked":2*len(polynomials)*cases}
