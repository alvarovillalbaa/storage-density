"""Bound the best differential heat measurement for four audited LFP laws."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import product
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-entropy-quintic-margin-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-entropy-quintic-margin-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_margin as parent
from run_margin import claim, digest, encode, need, read
from study import Interval as I
from binodal import logarithm, point_box, tilted_value

enclosure = parent.run_degree_six.prior.enclosure


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["quintic_margin_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified retuned quintic studies")
    sources = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in sources.items():
        src = OWNER / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want, "confined pinned thermodynamics")
    inherited, ref, t0, fit, method = parent.bind()
    need(read(parent.FREEZE) == method and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(parent.RESULT) == receipt["study_sha256"], "same frozen cases and contact boxes")
    original = read(parent.run_degree_six.RESULT)["arms"]
    retuned = {k: v["certificate"]["arms"]["quintic"] for k,v in read(parent.RESULT)["cases"].items()}
    gas = Q(inherited["isothermal_enthalpy"]["gas_constant_J_mol_K"])
    need(Q(inherited["figure6_holdout"]["temperature_C"]) == Q(plan["temperature_C"]), "same certified temperature")
    files = ("README.md", "protocol.json", "run_calorimetry.py", "audit_calorimetry.py")
    method = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {n: digest(HERE/n) for n in files}}
    delta = (Q(plan["temperature_C"])-ref)/t0
    return plan, t0*gas, delta, fit, (original | retuned), method


def refine(plan, case, normalized, delta):
    ln = logarithm(100, 36)
    derivative = [I(k)*x for k,x in enumerate(normalized) if k]
    initial = [tuple(map(Q,r)) for r in case["coexistence_contacts"]]
    left,right = [Q(trial["slope"]) for trial in case["trial_slopes"]]

    def trial(slope):
        boxes = [point_box(ln,1+delta,derivative,slope,*bounds,plan["stationary_root_bisections"]) for bounds in initial]
        need(all(p is not None for p in boxes), "refined roots stay in their certified outer basins")
        a,b = [tilted_value(ln,1+delta,normalized,slope,*box) for box in boxes]
        return {"slope":slope, "roots":boxes, "right_minus_left":(b-a).bounds()}

    # Keep the accepted endpoint witnesses. Refine them only with a strict sign.
    low,high = [{"slope":Q(v["slope"]), "roots":[tuple(map(Q,x)) for x in v["outer_stationary_points"]],
                 "right_minus_left":tuple(map(Q,v["right_minus_left"]))} for v in case["trial_slopes"]]
    for _ in range(plan["tangent_refinement_steps"]):
        middle = (left+right)/2
        row = trial(middle)
        a,b = row["right_minus_left"]
        if a > 0:
            low,left = row,middle
        elif b < 0:
            high,right = row,middle
        else:
            break
    return [low,high]


def features(plan, factor, delta, fit, models):
    required = {plan["target_law"], *plan["alternative_laws"]}
    need(set(models) == required, "complete four-law comparison")
    p = [I(0), I(0), *(I(*bounds) for bounds in fit["coefficients"]), I(0)]
    result = {}
    for law, values in models.items():
        case = values["300_C_isotherm"]
        need(case["status"] == "tangent_certified", "two-phase contacts certified at the comparison temperature")
        phi = [I(0), I(0), *(I(Q(v)/(k*(k-1))) for k,v in enumerate(values["excess_curvature"], 2))]
        h = [(a-b)*I(factor) for a,b in zip(p,phi,strict=True)]
        refined = refine(plan,case,[x+I(delta)*y for x,y in zip(p,phi,strict=True)],delta)
        a,b = [I(lo[0],hi[1]) for lo,hi in zip(refined[0]["roots"],refined[1]["roots"],strict=True)]
        low, high = map(Q, plan["nominal_composition_domain"])
        error = max(Q(plan["composition_frontier"]["radius_bounds"][1]), *map(Q,plan["composition_halfwidths"]))
        need(a.hi < low-error < high+error < b.lo, "every admitted sample is in the common two-phase span")
        second = [I(k*(k-1))*v for k,v in enumerate(h) if k >= 2]
        need(enclosure(second,a.lo,b.hi).hi < 0, "enthalpy chord slope decreases at both contacts")

        def slope(x,y):
            return sum((I((y**k-x**k)/(y-x))*h[k] for k in range(1,len(h))), I(0))

        chord_slope = I(slope(a.hi,b.hi).lo, slope(a.lo,b.lo).hi)
        center = (chord_slope.lo+chord_slope.hi)/2
        result[law] = {"h": h, "slope": chord_slope, "contacts": [a.bounds(), b.bounds()], "tangent":refined,
                       "g": [h[0],h[1]-I(center),*h[2:]], "slope_radius":chord_slope.hi-center}
    return result


def gap(a, b):
    return max(0, a.lo-b.hi, b.lo-a.hi)


def pair_solver(plan, laws, radius, decision_limit=None):
    target = plan["target_law"]
    alternatives = plan["alternative_laws"]
    spacing = Q(plan["minimum_nominal_pair_spacing"])
    domain = tuple(map(Q,plan["nominal_composition_domain"]))
    root = domain,domain
    tolerance = Q(plan["separation_tolerance_J_mol"])
    pending = []
    outside = []
    visited = 0

    @lru_cache(maxsize=16384)
    def heat(law,a,b):
        return enclosure(laws[law]["g"],a,b)

    @lru_cache(maxsize=48)
    def translation(law, offset):
        polynomial = laws[law]["g"]
        return [sum((I(comb(k,j)*offset**(k-j))*polynomial[k] for k in range(j,len(polynomial))),I(0))
                for j in range(len(polynomial))]

    @lru_cache(maxsize=16384)
    def contrast(law,a,b):
        probes = []
        for u,v in product((-radius,radius),repeat=2):
            diff = [p-q for p,q in zip(translation(target,u),translation(law,v),strict=True)]
            probes.append(enclosure(diff,a,b))
        return min(r.hi for r in probes),max(r.lo for r in probes)

    def benchmark(x,y):
        ranges = {law: heat(law,y-radius,y+radius)-heat(law,x-radius,x+radius)
                  + I(-v["slope_radius"],v["slope_radius"])*I(y-x-2*radius,y-x+2*radius) for law,v in laws.items()}
        scores = {law: gap(ranges[target], ranges[law]) for law in alternatives}
        return {"composition_pair": [x,y], "guaranteed_separation_J_mol": min(scores.values()),
                "differential_heat_J_mol": {k: v.bounds() for k,v in ranges.items()}, "separation_by_alternative_J_mol": scores}

    starts = [domain[0], *[domain[0] + (domain[1]-domain[0])*Q(i,12) for i in range(1,12)], domain[1]]
    previous = benchmark(*map(Q,plan["previous_point_pair"]))
    best = max((benchmark(x,y) for x,y in product(starts, repeat=2) if y-x >= spacing),
               key=lambda card: card["guaranteed_separation_J_mol"])
    if previous["guaranteed_separation_J_mol"] > best["guaranteed_separation_J_mol"]:
        best = previous

    def record(label, box):
        nonlocal visited,best
        visited += 1
        x,y = box
        if y[1]-x[0] < spacing:
            outside.append(label)
            return
        a,b = (sum(x)/2, sum(y)/2)
        if b-a >= spacing:
            cand = benchmark(a,b)
            if cand["guaranteed_separation_J_mol"] > best["guaranteed_separation_J_mol"]:
                best = cand
        span = max(abs(y[1]-x[0]),abs(y[0]-x[1]))+2*radius
        limits = []
        for law in alternatives:
            lx,hx = contrast(law,*x)
            ly,hy = contrast(law,*y)
            slope_padding = span*(laws[law]["slope_radius"]+laws[target]["slope_radius"])
            limits.append(max(0, ly-hx+slope_padding, lx-hy+slope_padding))
        upper = min(limits)
        heappush(pending,(-upper,label,box))

    record("",root)
    budget = plan["maximum_examined_boxes"]
    while pending and -pending[0][0] > best["guaranteed_separation_J_mol"]+tolerance and visited+2 <= budget:
        if decision_limit is not None and (best["guaranteed_separation_J_mol"] > decision_limit or -pending[0][0] <= decision_limit):
            break
        _,label,box = heappop(pending)
        x,y = box
        axis = int(y[1]-y[0] > x[1]-x[0])
        lo,hi = box[axis]
        middle = (lo+hi)/2
        for tag,part in (("0",(lo,middle)), ("1",(middle,hi))):
            child = (part,y) if axis == 0 else (x,part)
            record(label+tag,child)
    upper = -pending[0][0]
    lower = best["guaranteed_separation_J_mol"]
    need(lower <= upper, "ordered feasible and outer global bounds")
    status = "enclosed"
    if upper-lower > tolerance:
        status = "decision_proved" if decision_limit is not None and (lower > decision_limit or upper <= decision_limit) else "budget_limited"
    return {"status":status, "boxes_examined": visited,
            "separation_optimum_J_mol_bounds": [lower,upper], "per_read_error_supremum_J_mol_bounds": [lower/4,upper/4],
            "witness": best, "fixed_reference_pair": previous,
            "terminal_upper_bounds_J_mol": {label:-neg for neg,label,_ in pending}, "spacing_excluded": sorted(outside)}


def composition_frontier(plan, laws):
    options = plan["composition_frontier"]
    start, stop = map(Q,options["radius_bounds"])
    step = Q(options["radius_grid_step"])
    need(((stop-start)/step).denominator == 1, "exact composition grid")
    finer = plan | {"separation_tolerance_J_mol": options["separation_tolerance_J_mol"]}
    cutoff = 4*Q(options["independent_heat_error_per_read_J_mol"])
    tested = {}

    def at(i):
        radius = start+i*step
        if radius not in tested:
            pair = pair_solver(finer,laws,radius,cutoff)
            lower,upper = pair["separation_optimum_J_mol_bounds"]
            group = "supported" if lower > cutoff else "excluded" if upper <= cutoff else "unresolved"
            tested[radius] = {"decision":group, "comparison":pair}
        return tested[radius]["decision"]

    low,high = 0,int((stop-start)/step)
    need(at(low) == "supported" and at(high) == "excluded", "composition precision bracket starts with two proved endpoints")
    while high-low > 1:
        mid = (low+high)//2
        label = at(mid)
        if label == "supported":
            low = mid
        elif label == "excluded":
            high = mid
        else:
            left = mid-1 if at(mid-1) == "supported" else low
            right = mid+1 if at(mid+1) == "excluded" else high
            if (left,right) == (low,high):
                break
            low,high = left,right
    return {"status":"adjacent_grid" if high-low == 1 else "wider_bracket",
            "supported_and_excluded_radius": [start+low*step,start+high*step],
            "heat_separation_needed_J_mol": cutoff, "tested": {str(r):p for r,p in tested.items()}}


def build(plan, factor, delta, fit, models, marker):
    records = features(plan,factor,delta,fit,models)
    return marker | {"inputs": {law: {"contacts":r["contacts"], "enthalpy_slope_J_mol":r["slope"].bounds(),
                                     "refined_tangent":r["tangent"],
                                     "enthalpy_power_coefficients_J_mol": [i.bounds() for i in r["h"]]}
                               for law,r in records.items()},
                     "results": {r: pair_solver(plan,records,Q(r)) for r in plan["composition_halfwidths"]},
                     "composition_frontier": composition_frontier(plan,records)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh calorimetry study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned calorimetry method")
    marker = {"study":method["study"], "freeze_sha256":args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first,marker)
        claim(RESULT,build(*inputs,marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned calorimetry result")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == RESULT.read_bytes(), "byte-identical calorimetry replay")
        print(args.study_sha256)
    else:
        from audit_calorimetry import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(RESULT),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
