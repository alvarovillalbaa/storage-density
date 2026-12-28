"""Audit the family exclusion and supporting tangent with independent bounds."""

from decimal import Decimal, localcontext
from fractions import Fraction as Q
from itertools import groupby

from audit_entropy import all_positive, audit_gap
from audit_temperature import coefficients, contain, cover, range_from_products
from study import Interval as I, need


def decimal_log(x):
    # Decimal ln is correctly rounded; all audit arguments stay above 0.05.
    need(Q(1,20) <= x <= 1, "audit log argument away from zero")
    with localcontext() as ctx:
        ctx.prec = 55
        value = Q((Decimal(x.numerator)/Decimal(x.denominator)).ln())
    rounding = Q(1, 10**40)
    return I(value-rounding, value+rounding)


def spans(lo, hi, count):
    endpoints = [lo+Q(i, count)*(hi-lo) for i in range(count+1)]
    return zip(endpoints[:-1], endpoints[1:], strict=True)


def audit_exclusion(plan, ref, t0, name, fit, excess, result):
    settings = plan["monotone_heating_screen"]
    n = settings["cells_per_composition_axis"]
    w = Q(settings["test_warming_at_x"])
    plo, phi = map(Q, settings["li_poor_x_domains"][name])
    p = lambda x: range_from_products([I(0), I(1), I(-1)], x)
    y = fit["contacts"][2][0], fit["contacts"][3][1]
    need(fit["contacts"][0][1] < plo < phi < fit["contacts"][1][0]
         and phi < w < y[0] < y[1] < 1, "screened states inside frozen gaps")
    poor = [Q(t)-ref for t in plan["source"]["apex_temperature_C"]["left"]]
    dr = Q(plan["source"]["apex_temperature_C"]["right"][0])-ref
    need(0 < dr < min(poor), "positive temperature deltas")
    d = [I(k)*x for k,x in enumerate(excess) if k]
    rich = [(I(*domain), (I(t0/dr)*range_from_products(excess, domain)-I(1))/p(domain))
            for domain in spans(*y, 2*n)]
    positives = 0
    upper = None
    for domain, row in zip(spans(plo, phi, n), result["cells"], strict=True):
        need(tuple(map(Q,row["li_poor_cell"])) == domain, "contiguous Li-poor partition")
        if upper is None:
            upper = max(map(Q, row["warming_upper_by_temperature"]))
        upper = max(upper, *map(Q,row["warming_upper_by_temperature"]))
        for u in spans(*domain, 2):
            x = I(*u)
            p_x = p(u)
            x_val = I(t0)*range_from_products(excess, u)
            x_derivative = I(t0)*range_from_products(d, u)
            wdist = I(w)-x
            for delta in poor:
                # Positive W(w) forces c to exceed this expression.
                v = (x_val-I(delta))/(I(delta)*p_x)
                b = (x_derivative*p_x-(x_val-I(delta))*(I(1)-I(2)*x))/(I(delta)*p_x*p_x)
                c_lower = (-I(1/(w*(1-w)))-v-b*wdist)/(wdist*wdist)
                for pos, target in rich:
                    distance = pos-x
                    lower = v+b*distance+c_lower*distance*distance-target
                    positives += lower.lo > 0
    total = 8*n*n
    need(upper == Q(result["maximum_warming_upper"]), "same maximum stored upper bound")
    if result["status"] == "excluded":
        need(positives == total and upper < 0, "independent all-cell exclusion with positive warming")
    else:
        need(result["status"] == "unresolved" and upper >= 0, "retained unresolved exclusion")
    return {"status": result["status"], "positive_cell_endpoint_checks": positives, "cell_endpoint_checks": total}


def audit_isotherm(plan, ref, t0, fit, correction, outcome):
    settings = plan["figure6_holdout"]
    delta = (Q(settings["temperature_C"])-ref)/t0
    ca, cb, cc = correction
    p = [I(0), I(0), *(I(*bounds) for bounds in fit["coefficients"])]
    p[2] += I(delta*ca/2)
    p[3] += I(delta*cb/6)
    p[4] += I(delta*cc/12)
    dp = [I(k)*c for k,c in enumerate(p) if k]
    term = [I(1+delta), *[I(0) for _ in p[1:]]]
    for order, value in enumerate(p[2:], 2):
        v = I(order*(order-1))*value
        term[order-1] += v
        term[order] -= v
    checked = cover(plan, term, (Q(0),Q(1)), outcome["curvature_cover"])
    if outcome["status"] != "tangent_certified":
        need(outcome["status"] in {"curvature_unresolved", "tangent_unresolved"}, "preserved isotherm failure")
        return {"status": outcome["status"]}
    groups = [(sign, [iv for _,iv in members]) for sign,members in groupby(checked, key=lambda row: row[0])]
    need([sign for sign,_ in groups] == [1,0,-1,0,1] and not outcome["curvature_cover"]["pending"],
         "single van der Waals loop")
    boxes = [(ivs[0][0],ivs[-1][1]) for sign,ivs in groups if sign == 0]
    need(boxes == [tuple(map(Q,r)) for r in outcome["curvature_roots"]], "same two possible curvature roots")
    change = [I(k)*c for k,c in enumerate(term) if k]
    need(range_from_products(change, boxes[0]).hi < 0 < range_from_products(change, boxes[1]).lo, "exactly two simple roots")

    def slope(x):
        return I(1+delta)*(decimal_log(x)-decimal_log(1-x))+range_from_products(dp,(x,x))

    def energy(a,b,s):
        t = I(a,b)
        logs = I(decimal_log(a).lo,decimal_log(b).hi)
        vacancies = I(decimal_log(1-b).lo,decimal_log(1-a).hi)
        return I(1+delta)*(t*logs+(I(1)-t)*vacancies)+range_from_products(p,(a,b))-I(s)*t

    saved_boxes = []
    for s, row in zip(map(Q, settings["test_tangent_slopes"]), outcome["test_slopes"], strict=True):
        need(Q(row["slope"]) == s, "same trial slope")
        intervals = [tuple(map(Q,r)) for r in row["outer_stationary_points"]]
        (a,b),(c,d) = intervals
        need(0 < a < b < boxes[0][0] and boxes[1][1] < c < d < 1, "outer strictly convex branches")
        need(all(slope(a).hi < s < slope(b).lo for a,b in intervals), "two certified minima for the tilt")
        actual = energy(c,d,s)-energy(a,b,s)
        contain(row["tilted_right_minus_left"], actual)
        saved_boxes.append((intervals, actual))
    left, right = saved_boxes
    need(left[1].lo > 0 > right[1].hi, "opposite energy-order signs and one supporting tangent")
    contact = [(a[0], b[1]) for a,b in zip(left[0],right[0],strict=True)]
    need(contact == [tuple(map(Q,r)) for r in outcome["coexistence_contacts"]], "same binodal contact enclosure")
    expected = [max(a,Q(c)) <= min(b,Q(d)) for (a,b),(c,d) in zip(contact,settings["li_poor_contacts"],strict=True)]
    need(expected == outcome["intersects_figure6"], "held-out composition comparison")
    return {"status": "tangent_certified", "coexistence_contacts": contact, "tests_passed": 2, "intersects_figure6": expected}


def audit(plan, ref, t0, fits, result, marker):
    need(all(result[k] == v for k,v in marker.items()) and set(result["fits"]) == set(fits), "frozen entropy study identity")
    checked = {}
    for name, fit in fits.items():
        row = result["fits"][name]
        excess = coefficients(fit)
        excess[0] -= I(1)
        checked[name] = {"exclusion": audit_exclusion(plan, ref, t0, name, fit, excess, row["exclusion"])}
        if name == "quintic":
            outcome = row["witness"]
            a,b,c = map(Q,outcome["coefficients"])
            w = list(map(I,(1,a,b-a,c-b,-c)))
            warming = all_positive(outcome["warming_cover"],w,(Q(0),Q(1)),plan)
            need(outcome["status"] == ("positive_warming" if warming else "warming_unresolved"), "same warming status")
            checked[name]["positive_warming"] = warming
            if warming:
                xl,xr,yl,yr = fit["contacts"]
                checked[name]["closures"] = {key:audit_gap(plan,ref,t0,excess,w,pair,key,outcome["gaps"][key])
                                              for key,pair in (("left",(xl,xr)),("right",(yl,yr)))}
                checked[name]["isotherm"] = audit_isotherm(plan,ref,t0,fit,(a,b,c),outcome["isotherm"])
    return {"status": "PASS", "fits": checked}
