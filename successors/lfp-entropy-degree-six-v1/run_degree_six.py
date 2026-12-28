"""Construct matched degree-five and degree-six excess-entropy laws."""

import argparse
from fractions import Fraction as Q
from itertools import groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.with_name("lfp-entropy-retuning-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-entropy-retuning-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0,str(PREVIOUS))
import run_retuning
from binodal import logarithm, point_box, tilted_value
from study import Interval as I, claim, digest, encode, need, read

entropy = run_retuning.ancestor.entropy
prior = run_retuning.ancestor.prior


def bind():
    plan = read(HERE/"protocol.json")
    pin = plan["retuning_receipt_sha256"]
    proof = read(RECEIPT)
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"]
         and proof["status"] == proof["independent_audit"]["status"] == "PASS"
         and proof["independent_audit"]["family_result"] == "family_excluded","verified continuous retuning receipt")
    paths = proof["files_sha256"] | {str(RECEIPT.relative_to(OWNER)):pin}
    for path,want in paths.items():
        src = OWNER/path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want,"confined exact input")
    old,ref,t0,fit,method = run_retuning.bind()
    need(read(run_retuning.FREEZE) == method and digest(run_retuning.FREEZE) == proof["freeze_sha256"]
         and digest(run_retuning.RESULT) == proof["study_sha256"],"same frozen predecessor")
    names = ("README.md","protocol.json","run_degree_six.py","audit_degree_six.py")
    frozen = {"study":plan["study"],"source_sha256":paths,"files_sha256":{n:digest(HERE/n) for n in names}}
    return old | plan,ref,t0,fit,frozen


def base_curvature(plan,ref,t0,N):
    center = [(c.lo+c.hi)/2 for c in N]
    derivative = [i*c for i,c in enumerate(center) if i]
    values = []
    for side in ("left","right"):
        target = plan["closure_targets"][side]
        x,t = Q(target["x"]),Q(target["temperature_C"])
        p = x*(1-x)
        need(0 < x < 1 and t > ref,"interior warm target")
        v = (t0/(t-ref)*entropy.evaluate(center,x)-1)/p
        m = (t0/(t-ref)*entropy.evaluate(derivative,x)-v*(1-2*x))/p
        values.append((x,v,m))
    (x,v,m),(y,w,n) = values
    h = y-x
    need(h > 0,"ordered apices")
    a = (3*(w-v)/h-2*m-n)/h
    b = (2*(v-w)/h+m+n)/h**2
    powers = (v-m*x+a*x*x-b*x**3,m-2*a*x+3*b*x*x,a-3*b*x,b)
    grid = plan["base_rounding_denominator"]
    base = [Q(round(c*grid),grid) for c in powers]+[Q(0)]
    adjustment = (x*x*y*y,-2*x*y*(x+y),x*x+4*x*y+y*y,-2*(x+y),Q(1))
    return base,adjustment


def extrema_spans(cover,domain):
    for sign,group in groupby(sorted(cover["leaves"]),key=lambda tag:cover["leaves"][tag]["sign"]):
        tags = list(group)
        if sign == 0:
            yield prior.cell_range(domain,tags[0])[0],prior.cell_range(domain,tags[-1])[1]


def minimum_rate(plan,rate):
    domain = (Q(0),Q(1))
    cover = prior.derivative_cover(plan,prior.derivative(rate),domain)
    result = {"stationary_cover":cover,"status":"minimum_unresolved"}
    if cover["pending"]:
        return result
    locations = [(Q(0),Q(0)),*extrema_spans(cover,domain),(Q(1),Q(1))]
    candidates = []
    for a,b in locations:
        mid = (a+b)/2
        candidates.append({"x":[a,b],"W":[prior.enclosure(rate,a,b).lo,prior.enclosure(rate,mid,mid).hi]})
    minima = [min(row["W"][i] for row in candidates) for i in range(2)]
    return result | {"status":"positive" if minima[0] > 0 else "minimum_unresolved","candidates":candidates,"W_min":minima}


def curvature(N,rate,delta):
    N = N+[I(0)]*(len(rate)-len(N))
    return [I(delta)*w-e for w,e in zip(rate,N,strict=True)]


def isotherm(plan,target,ref,t0,normalized,N,rate):
    settings = plan["figure6_holdout"]
    dt = (Q(settings["temperature_C"])-ref)/t0
    numerator = curvature(N,rate,dt)
    domain = (Q(0),Q(1))
    cover = prior.derivative_cover(plan,numerator,domain)
    result = {"curvature_cover":cover,"status":"curvature_unresolved"}
    pattern = [sign for sign,_ in groupby(cover["leaves"][tag]["sign"] for tag in sorted(cover["leaves"]))]
    if cover["pending"] or pattern != [1,0,-1,0,1]:
        return result
    roots = list(extrema_spans(cover,domain))
    left,right = [tuple(map(Q,row)) for row in plan["300_C_convex_search_domains"]]
    derivative = prior.derivative(numerator)
    if not (0 < left[0] < left[1] < roots[0][0] < roots[1][1] < right[0] < right[1] < 1
            and prior.enclosure(derivative,*roots[0]).hi < 0 < prior.enclosure(derivative,*roots[1]).lo):
        return result
    result.update({"status":"tangent_unresolved","curvature_roots":roots,"trial_slopes":[]})
    deriv = prior.derivative(normalized)
    ln = logarithm(settings["log_series_terms"],settings["log_decimal_places"])
    for slope in map(Q,target["300_C_tilt_bracket"]):
        pair = [point_box(ln,1+dt,deriv,slope,*bounds,settings["slope_root_bisections"]) for bounds in (left,right)]
        if None in pair:
            return result
        a,b = [tilted_value(ln,1+dt,normalized,slope,*box) for box in pair]
        result["trial_slopes"].append({"slope":slope,"outer_stationary_points":pair,"right_minus_left":(b-a).bounds()})
    lo,hi = result["trial_slopes"]
    if not (lo["slope"] < hi["slope"] and lo["right_minus_left"][0] > 0 > hi["right_minus_left"][1]):
        return result
    contacts = [(a[0],b[1]) for a,b in zip(lo["outer_stationary_points"],hi["outer_stationary_points"],strict=True)]
    matches = [Q(a) <= lo <= hi <= Q(b) for (a,b),(lo,hi) in zip(settings["li_poor_contacts"],contacts,strict=True)]
    return result | {"status":"tangent_certified","coexistence_contacts":contacts,"contacts_inside_figure6":matches}


def heat(plan,t0,enthalpy,contacts):
    model = plan["isothermal_enthalpy"]
    x = Q(model["x"])
    (a,b),(c,d) = contacts
    need(a <= b < x < c <= d,"interior bulk composition for the heat comparison")
    a_center,b_center = (a+b)/2,(c+d)/2
    midpoint = [(i.lo+i.hi)/2 for i in enthalpy]
    a_value,b_value = [entropy.evaluate(midpoint,t) for t in (a_center,b_center)]
    shift = (b_value-a_value)/(b_center-a_center)
    h = [enthalpy[0]-I(a_value-shift*a_center),enthalpy[1]-I(shift),*enthalpy[2:]]
    lam = (I(c,d)-I(x))/(I(c,d)-I(a,b))
    contrast = prior.enclosure(h,x,x)-lam*prior.enclosure(h,a,b)-(I(1)-lam)*prior.enclosure(h,c,d)
    return (contrast*I(t0*Q(model["gas_constant_J_mol_K"]))).bounds()


def make_model(plan,ref,t0,fit,marker):
    N = prior.cooling_polynomial(fit["coefficients"])
    N[0] -= I(1)
    base,shape = base_curvature(plan,ref,t0,N)
    P = [I(0),I(0),*(I(*span) for span in fit["coefficients"]),I(0)]
    alo,ahi,blo,bhi = fit["contacts"]
    output = {}
    for name,target in plan["arms"].items():
        k = Q(target["quartic_curvature_amplitude"])
        c = [a+k*d for a,d in zip(base,shape,strict=True)]
        rate = entropy.multiply(list(map(I,c)),[I(0),I(1),I(-1)])
        rate[0] += I(1)
        check = minimum_rate(plan,rate)
        arm = {"excess_curvature":c,"warming_minimum":check}
        output[name] = arm
        if check["status"] != "positive":
            continue
        arm["closures"] = {key:entropy.compare_closure(plan,ref,t0,N,rate,pair,key)
                          for key,pair in (("left",(alo,ahi)),("right",(blo,bhi)))}
        dt = (Q(plan["figure6_holdout"]["temperature_C"])-ref)/t0
        phi = [I(0),I(0),*(I(v/(i*(i-1))) for i,v in enumerate(c,2))]
        normalized = [a+I(dt)*d for a,d in zip(P,phi,strict=True)]
        arm["300_C_isotherm"] = isotherm(plan,target,ref,t0,normalized,N,rate)
        if arm["300_C_isotherm"]["status"] == "tangent_certified":
            arm["homogeneous_minus_two_phase_enthalpy_J_mol"] = heat(plan,t0,[p-d for p,d in zip(P,phi,strict=True)],
                                                                     arm["300_C_isotherm"]["coexistence_contacts"])
        thermal = []
        for case in plan["high_temperature_comparison"]["cases"]:
            numerator = curvature(N,rate,(Q(case["temperature_C"])-ref)/t0)
            cover = prior.derivative_cover(plan,numerator,(Q(0),Q(1)))
            thermal.append(case | {"coverage":cover,"modeled_phase":"homogeneous" if entropy.positive(cover) else "unresolved"})
        arm["high_temperature_comparison"] = thermal
    return marker | {"hermite_control":base,"null_shape":shape,"arms":output}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(),"fresh degree-six entropy study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned degree-six entropy method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first,marker)
        claim(RESULT,make_model(*inputs,marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256,"pinned degree-six entropy outcome")
    if args.action == "replay":
        need(encode(make_model(*inputs,marker)) == RESULT.read_bytes(),"byte-identical degree-six entropy replay")
        print(digest(RESULT))
    else:
        from audit_degree_six import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(RESULT),marker) | {"study_sha256":digest(RESULT)}))


if __name__ == "__main__":
    main()
