"""Independently verify both warming laws and the resulting phase checks."""

from fractions import Fraction as Q
from itertools import groupby

from audit_entropy import all_positive, audit_gap
from audit_quartic_entropy import decimal_log
from audit_temperature import coefficients, contain, cover, range_from_products
from study import Interval as I, need


def derive(poly):
    return [I(i)*c for i,c in enumerate(poly) if i]


def numerator(polynomial,delta):
    out = [I(1+delta),*(I(0) for _ in polynomial[1:])]
    for i,c in enumerate(polynomial[2:],2):
        value = I(i*(i-1))*c
        out[i-1] += value
        out[i] -= value
    return out


def bands(checked):
    roots = []
    for sign,group in groupby(checked,key=lambda row:row[0]):
        if sign == 0:
            spans = [domain for _,domain in group]
            roots.append((spans[0][0],spans[-1][1]))
    return roots


def audit_minimum(plan,rate,saved):
    domain = (Q(0),Q(1))
    checked = cover(plan,derive(rate),domain,saved["stationary_cover"])
    if saved["stationary_cover"]["pending"]:
        need(saved["status"] == "minimum_unresolved","unresolved warming minimum retained")
        return False
    areas = [(Q(0),Q(0)),*bands(checked),(Q(1),Q(1))]
    bounds = []
    for (a,b),row in zip(areas,saved["candidates"],strict=True):
        need(tuple(map(Q,row["x"])) == (a,b),"all stationary regions and both endpoints")
        mid = (a+b)/2
        bounds.append(contain(row["W"],I(range_from_products(rate,(a,b)).lo,range_from_products(rate,(mid,mid)).hi)))
    lo,hi = [min(v[i] for v in bounds) for i in range(2)]
    need(tuple(map(Q,saved["W_min"])) == (lo,hi) and saved["status"] == ("positive" if lo > 0 else "minimum_unresolved"),
         "same global warming minimum")
    return lo > 0


def audit_contact(plan,arm_options,normalized,delta,row):
    phase = numerator(normalized,delta)
    checked = cover(plan,phase,(Q(0),Q(1)),row["curvature_cover"])
    if row["status"] != "tangent_certified":
        need(row["status"] in {"curvature_unresolved","tangent_unresolved"},"unresolved tangent retained")
        return {"status":row["status"]}
    pattern = [sign for sign,_ in groupby(v[0] for v in checked)]
    need(not row["curvature_cover"]["pending"] and pattern == [1,0,-1,0,1],"complete single-loop shape")
    first,second = bands(checked)
    need([first,second] == [tuple(map(Q,r)) for r in row["curvature_roots"]],"same curvature roots")
    derivative = derive(phase)
    need(range_from_products(derivative,first).hi < 0 < range_from_products(derivative,second).lo,"each root unique")
    d_poly = derive(normalized)

    def slope(x):
        return I(1+delta)*(decimal_log(x)-decimal_log(1-x))+range_from_products(d_poly,(x,x))

    def value(lo,hi,s):
        domain = I(lo,hi)
        log_li = I(decimal_log(lo).lo,decimal_log(hi).hi)
        log_empty = I(decimal_log(1-hi).lo,decimal_log(1-lo).hi)
        return I(1+delta)*(domain*log_li+(I(1)-domain)*log_empty)+range_from_products(normalized,(lo,hi))-I(s)*domain

    diffs,points = [],[]
    for t,trial in zip(map(Q,arm_options["300_C_tilt_bracket"]),row["trial_slopes"],strict=True):
        need(t == Q(trial["slope"]),"same tangent test slope")
        (a,b),(c,d) = [tuple(map(Q,span)) for span in trial["outer_stationary_points"]]
        need(0 < a < b < first[0] and second[1] < c < d < 1,"both outer convex basins")
        need(slope(a).hi < t < slope(b).lo and slope(c).hi < t < slope(d).lo,"stationary points independently bracketed")
        band = value(c,d,t)-value(a,b,t)
        contain(trial["right_minus_left"],band)
        diffs.append(band)
        points.append((a,b,c,d))
    need(diffs[0].lo > 0 > diffs[1].hi,"a common supporting tangent between the two tested tilts")
    contacts = [(points[0][i],points[1][i+1]) for i in (0,2)]
    need(contacts == [tuple(map(Q,v)) for v in row["coexistence_contacts"]],"same contacts by monotonicity")
    flags = [Q(a) <= lo <= hi <= Q(b) for (a,b),(lo,hi) in zip(plan["figure6_holdout"]["li_poor_contacts"],contacts,strict=True)]
    need(flags == row["contacts_inside_figure6"],"same graphical compatibility per contact")
    return {"status":"tangent_certified","contacts_inside_figure6":flags,"tested_tilts":len(diffs)}


def audit_heat(plan,t0,p,contacts,saved):
    (alo,ahi),(blo,bhi) = [tuple(map(Q,v)) for v in contacts]
    x = Q(plan["isothermal_enthalpy"]["x"])
    need(alo <= ahi < x < blo <= bhi,"lever-rule compositions straddle the heat probe")
    d = Q(plan["isothermal_enthalpy"]["gas_constant_J_mol_K"])*t0

    def powers(a,k):
        return [I(a.lo**i,a.hi**i) for i in range(k)]

    a,b = I(alo,ahi),I(blo,bhi)
    u,v,w = (powers(c,len(p)-1) for c in (a,I(x),b))
    # The second monomial divided difference is the complete homogeneous sum.
    divided = I(0)
    for n,c in enumerate(p[2:]):
        moment = sum((u[i]*v[j]*w[n-i-j] for i in range(n+1) for j in range(n-i+1)),I(0))
        divided += moment*c
    independent = I(d)*(I(x)-a)*(I(x)-b)*divided
    lo,hi = map(Q,saved)
    need(min(lo,independent.lo) > 0 and max(lo,independent.lo) <= min(hi,independent.hi),"independent positive enthalpy contrast")
    return independent.bounds()


def audit(plan,ref,t0,fit,result,marker):
    need(all(result[k] == v for k,v in marker.items()) and set(result["arms"]) == set(plan["arms"]),"same frozen study")
    base = list(map(Q,result["hermite_control"]))
    shape = list(map(Q,result["null_shape"]))
    x,y = [Q(plan["closure_targets"][key]["x"]) for key in ("left","right")]
    expected = [Q(0)]*5
    for i,p in enumerate((x*x,-2*x,Q(1))):
        for j,q in enumerate((y*y,-2*y,Q(1))):
            expected[i+j] += p*q
    need(len(base) == 5 and base[-1] == 0 and shape == expected,"exact double zeros at the frozen apex compositions")
    N = coefficients(fit)
    N[0] -= I(1)
    for key in ("left","right"):
        target = plan["closure_targets"][key]
        q,T = Q(target["x"]),Q(target["temperature_C"])
        mass = q*(1-q)
        k = t0/(T-ref)
        A = (I(k)*range_from_products(N,(q,q))-I(1))/I(mass)
        B = (I(k)*range_from_products(derive(N),(q,q))-I(1-2*q)*A)/I(mass)
        unit = Q(1,2*plan["base_rounding_denominator"])
        errors = [unit*sum(q**i for i in range(4)),unit*sum(i*q**(i-1) for i in range(1,4))]
        for value,saved,error in ((A,sum(c*q**i for i,c in enumerate(base)),errors[0]),
                                  (B,sum(i*c*q**(i-1) for i,c in enumerate(base) if i),errors[1])):
            need(value.lo-error <= saved <= value.hi+error,"rounded Hermite value and derivative at both apices")
    p = [I(0),I(0),*(I(*span) for span in fit["coefficients"]),I(0)]
    checks = {}
    for label,arm_plan in plan["arms"].items():
        row = result["arms"][label]
        k = Q(arm_plan["quartic_curvature_amplitude"])
        abc = [v+k*d for v,d in zip(base,shape,strict=True)]
        need(list(map(Q,row["excess_curvature"])) == abc,"only the quartic curvature amplitude changes")
        phi = [I(0),I(0),*(I(c/(i*(i-1))) for i,c in enumerate(abc,2))]
        rate = numerator(phi,Q(0))
        warmed = audit_minimum(plan,rate,row["warming_minimum"])
        checks[label] = {"positive_warming":warmed}
        if not warmed:
            continue
        a,b,c,d = fit["contacts"]
        checks[label]["closure_checks"] = {key:audit_gap(plan,ref,t0,N,rate,pair,key,row["closures"][key])
                                            for key,pair in (("left",(a,b)),("right",(c,d)))}
        delta = (Q(plan["figure6_holdout"]["temperature_C"])-ref)/t0
        normalized = [a+I(delta)*b for a,b in zip(p,phi,strict=True)]
        contacts = row["300_C_isotherm"]
        isotherm = audit_contact(plan,arm_plan,normalized,delta,contacts)
        checks[label]["300_C_isotherm"] = isotherm
        if isotherm["status"] == "tangent_certified":
            checks[label]["independent_enthalpy_J_mol"] = audit_heat(plan,t0,[a-b for a,b in zip(p,phi,strict=True)],
                                                                     contacts["coexistence_contacts"],row["homogeneous_minus_two_phase_enthalpy_J_mol"])
        matched = 0
        for case,saved in zip(plan["high_temperature_comparison"]["cases"],row["high_temperature_comparison"],strict=True):
            need(all(v == saved[key] for key,v in case.items()) and 0 < Q(case["x"]) < 1,"same independent phase observation")
            delta = (Q(case["temperature_C"])-ref)/t0
            warmed_poly = [a+I(delta)*b for a,b in zip(p,phi,strict=True)]
            positive = all_positive(saved["coverage"],numerator(warmed_poly,delta),(Q(0),Q(1)),plan)
            need(saved["modeled_phase"] == ("homogeneous" if positive else "unresolved"),"same high-temperature convexity")
            matched += positive
        checks[label]["independent_cases_homogeneous"] = matched
    return {"status":"PASS","arms":checks}
