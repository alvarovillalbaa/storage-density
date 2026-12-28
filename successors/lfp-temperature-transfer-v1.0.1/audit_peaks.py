"""Reconstruct every stationary candidate and both warming-rate comparisons."""

from fractions import Fraction as Q

from audit_temperature import audit as audit_initial, coefficients, contain, cover, match, range_from_products
from study import Interval as I, need


def audit_gap(plan, poly, pair, side, inherited, row):
    a,b = pair
    c,d = a[0],b[1]
    deriv = [I(k)*poly[k] for k in range(1,len(poly))]
    second = [I(k*(k-1))*poly[k] for k in range(2,len(poly))]
    proof = inherited["derivative_cover"]
    signed = cover(plan,deriv,(c,d),proof)
    if proof["pending"]:
        need(row["status"] == "incomplete_initial_cover","retained incomplete precursor")
        return {"status": row["status"]}
    intervals = [(c,c)]
    previous_unknown = False
    for sign,(lo,hi) in signed:
        if sign == 0:
            if previous_unknown:
                need(intervals[-1][1] == lo,"adjacent uncertainty cells")
                intervals[-1] = intervals[-1][0],hi
            else:
                intervals.append((lo,hi))
        previous_unknown = not sign
    intervals.append((d,d))
    bands = []
    for record,x in zip(row["candidates"],intervals,strict=True):
        need(tuple(map(Q,record["x"])) == x,"exhaustive extrema and endpoints")
        midpoint = sum(x)/2
        e1 = range_from_products(poly,(midpoint,midpoint))
        e2 = range_from_products(poly,x)
        bands.append(contain(record["B"],I(e1.lo,e2.hi)))
    highest = max(range(len(bands)),key=lambda i: bands[i][0])
    dominance = bands[highest][0]-max(v[1] for i,v in enumerate(bands) if i != highest)
    if dominance <= 0:
        need(row["status"] == "maximum_unresolved","no strictly winning region")
        return {"status": row["status"],"candidates": len(bands)}
    root = intervals[highest]
    need(tuple(map(Q,row["maximum_x"])) == root,"same winning region")
    _, concavity = contain(row["maximum_second_derivative"],range_from_products(second,root))
    low,high = bands[highest]
    if not (a[1] < root[0] < root[1] < b[0] and concavity < 0 and low > 1):
        need(row["status"] == "maximum_unresolved","precursor shape retained")
        return {"status": row["status"],"candidates": len(bands)}
    need(row["status"] == "closure_certified" and tuple(map(Q,row["maximum_B"])) == (low,high),
         "global closure under heating")
    ref,offset = Q(plan["reference_temperature_C"]),Q(plan["kelvin_offset"])
    T0 = ref+offset
    temp = I(T0*low-offset,T0*high-offset)
    match(row["closure_C"],temp)
    benchmark = I(*plan["figure6"]["apex_C"][side])
    match(row["figure6_apex_C"],benchmark)
    match(row["closure_minus_apex_C"],I(temp.lo-benchmark.hi,temp.hi-benchmark.lo))
    overlap = max(temp.lo,benchmark.lo) <= min(temp.hi,benchmark.hi)
    need(row["figure6_intersection"] == overlap,"graphical temperature comparison")
    match(row["required_warming_slope"],
          I((temp.lo-ref)/(benchmark.hi-ref),(temp.hi-ref)/(benchmark.lo-ref)))
    return {"status": row["status"],"candidates": len(bands),"positive_domination_margin": dominance,
            "figure6_intersection": overlap}


def audit(plan, fits, first, result, marker):
    initial = audit_initial(plan,fits,first,{key:first[key] for key in ("study","freeze_sha256")})
    need(initial["status"] == "PASS","retained first-stage coverage")
    need(all(result[k] == v for k,v in marker.items()) and set(result["fits"]) == set(fits),"same frozen successor")
    audited = {}
    for name,fit in fits.items():
        poly = coefficients(fit)
        a,b,c,d = fit["contacts"]
        row = result["fits"][name]
        gaps = row["gaps"]
        need(set(gaps) == {"left","right"},"complete gap roster")
        checked = {side:audit_gap(plan,poly,pair,side,first["fits"][name]["gaps"][side],gaps[side])
                   for side,pair in (("left",(a,b)),("right",(c,d)))}
        compatible = None
        if all(g["status"] == "closure_certified" for g in checked.values()):
            bands = [I(*g["required_warming_slope"]) for g in gaps.values()]
            compatible = max(v.lo for v in bands) <= min(v.hi for v in bands)
        need(compatible == row["required_common_slope_intersection"],"same common warming-rate comparison")
        audited[name] = checked | {"common_rate_intersection": compatible}
    return {"status": "PASS","initial_certificate_rechecked": True,"fits": audited}
