"""Compare offset-free readout regions and certify continuum ambiguity."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations, product
from math import ceil, comb, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-calorimetry-gain-v1.2")
RECEIPT = OWNER / "docs/results/2026/12-04/lfp-calorimetry-gain-refinement-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_refined_gain as parent
from run_refined_gain import I, claim, digest, enclosure, encode, heat_curves, need, poly_value, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["refined_gain_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified refined heat laws")
    paths = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)):pin}
    for path,want in paths.items():
        src = OWNER / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want,"confined exact heat inputs")
    _,prior,factor,delta,fit,laws,source,_,previous = parent.bind()
    need(read(parent.FREEZE) == previous and digest(parent.FREEZE) == receipt["freeze_sha256"] and
         digest(parent.RESULT) == receipt["study_sha256"], "same certified contacts and slope bounds")
    files = ("README.md","protocol.json","run_three_reads.py","audit_three_reads.py")
    method = {"study":plan["study"], "source_sha256":paths, "files_sha256":{n:digest(HERE/n) for n in files}}
    return plan,prior,factor,delta,fit,laws,source,read(parent.RESULT),method


def compositions(plan,prior):
    a,b = map(Q,prior["nominal_composition_domain"])
    step = Q(plan["nominal_composition_step"])
    need(step > 0 and ((b-a)/step).denominator == 1, "exact composition grid endpoints")
    extra = set(map(Q,plan["supplementary_compositions"]))
    need(all(a <= x <= b for x in extra), "registered extra nominal compositions in domain")
    return sorted(extra | {a+i*step for i in range(int((b-a)/step)+1)})


def heat_intervals(x, radius, poly, slope_radius, scale):
    a,b = x-radius,x+radius
    uncertainty = I(-slope_radius,slope_radius)
    deriv = [I(k)*v for k,v in enumerate(poly) if k]
    probes = [poly_value(poly,z)+uncertainty*I(z) for z in (a,x,b)]
    if poly_value(deriv,b).lo > slope_radius or poly_value(deriv,a).hi < -slope_radius:
        lo,hi = min(v.lo for v in probes[::2]),max(v.hi for v in probes[::2])
    else:
        lo,hi = (enclosure(poly,a,b)+uncertainty*I(a,b)).bounds()
    outer = floor(lo*scale),ceil(hi*scale)
    inner = ceil(min(v.hi for v in probes)*scale),floor(max(v.lo for v in probes)*scale)
    need(outer[0] <= inner[0] <= inner[1] <= outer[1], "nonempty certified inner heat interval")
    return outer,inner


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def hull(points):
    ordered = sorted(set(points))
    if len(ordered) < 2:
        return ordered
    result = []
    for order in (ordered,reversed(ordered)):
        edge = []
        for point in order:
            while len(edge)>1 and cross(edge[-2],edge[-1],point) <= 0:
                edge.pop()
            edge.append(point)
        result.extend(edge[:-1])
    return result


def readout(boxes,gain):
    n,d = gain.numerator,gain.denominator
    points = [tuple((value-first)*g for value in other)
              for (first,*other),g in product(product(*boxes),(d-n,d+n))]
    if len(boxes) == 2:
        return min(points),max(points)
    return hull(points)


def separation(first, second, scale, arity):
    if arity == 2:
        gap = max(0,first[0][0]-second[1][0],second[0][0]-first[1][0])
        return Q(gap,4*scale),(1,)
    axes = [(1,0),(0,1),(1,-1)]
    for poly in (first,second):
        axes.extend((a[1]-b[1],b[0]-a[0]) for a,b in zip(poly,poly[1:]+poly[:1],strict=True) if a != b)
    best_n,best_d,axis = 0,1,(1,0)
    for u,v in axes:
        x,y = [u*p+v*q for p,q in first],[u*p+v*q for p,q in second]
        n,d = max(min(x)-max(y),min(y)-max(x)),2*(abs(u)+abs(v)+abs(u+v))
        if n*best_d > best_n*d:
            best_n,best_d,axis = n,d,(u,v)
    return Q(best_n,best_d*scale),axis


def grid_optimum(roster,bands,designs,gain,scale,arity):
    target,*alternatives = roster
    lower,upper = Q(0),Q(0)
    witness,axes = designs[0],{law:(1,)*(arity-1) for law in alternatives}
    projected_scale = scale*gain.denominator
    for design in designs:
        for slot in (0,1):
            regions = {law:readout([bands[law][i][slot] for i in design],gain) for law in roster}
            margins = {law:separation(regions[target],regions[law],projected_scale,arity) for law in alternatives}
            budget = min(a for a,_ in margins.values())
            if slot == 0 and budget > lower:
                lower,witness,axes = budget,design,{k:v[1] for k,v in margins.items()}
            elif slot == 1:
                upper = max(upper,budget)
    need(lower <= upper, "nested optimal per-read error bounds on the grid")
    return {"designs":len(designs),"per_read_error_supremum_J_mol":[lower,upper],
            "witness_grid_indices":witness,"witness_normal_by_alternative":axes}


def corner_polynomials(factor,fit,laws,refined,target,other,radius):
    base = [I(0),I(0),*(I(*span)*I(factor) for span in fit["coefficients"]),I(0)]

    def components(law):
        entropy = [Q(0),Q(0),*(factor*Q(v)/(k*(k-1)) for k,v in enumerate(laws[law]["excess_curvature"],2))]
        slope = I(*refined[law]["enthalpy_slope_J_mol"])
        return entropy,slope

    first,first_slope = components(target)
    second,second_slope = components(other)
    shifts = (-radius,Q(0),radius)
    formulas = []
    for u,v in product(shifts,repeat=2):
        coefficients = []
        for j in range(len(base)):
            coefficient = I(0)
            for k in range(j,len(base)):
                a,b = comb(k,j)*u**(k-j),comb(k,j)*v**(k-j)
                coefficient += I(a-b)*base[k]+I(b*second[k]-a*first[k])
            coefficients.append(coefficient)
        coefficients[0] += I(v)*second_slope-I(u)*first_slope
        coefficients[1] += second_slope-first_slope
        formulas.append(coefficients)
    return formulas


def cover(domain,polynomials,sign,plan):
    oriented = [[I(sign)*v for v in p] for p in polynomials]
    tolerance = Q(plan["cover_tolerance_J_mol"])
    queue = []
    best = None
    visited = 0

    @lru_cache(maxsize=2048)
    def point(x):
        return min(poly_value(p,x).lo for p in oriented)

    def add(code,a,b):
        nonlocal visited,best
        visited += 1
        upper = min(enclosure(p,a,b).hi for p in oriented)
        tested = max((point(x),x) for x in (a,(a+b)/2,b))
        best = tested if best is None else max(best,tested)
        heappush(queue,(-upper,code,a,b))

    add("",*domain)
    while -queue[0][0]-best[0] > tolerance and visited+2 <= plan["maximum_cover_cells_per_orientation"]:
        _,code,a,b = heappop(queue)
        center = (a+b)/2
        add(code+"0",a,center)
        add(code+"1",center,b)
    return {"upper_J_mol":-queue[0][0], "corner_point_lower_J_mol":best[0], "nominal_witness":best[1],
            "cells_examined":visited, "tiles":{code:-value for value,code,_,_ in queue}}


def build(plan,prior,factor,delta,fit,laws,source,refined,marker):
    xs = compositions(plan,prior)
    scale = plan["heat_range_quantization_per_J_mol"]
    spacing = Q(prior["minimum_nominal_pair_spacing"])
    radius = Q(plan["composition_halfwidth"])
    domain = tuple(map(Q,prior["nominal_composition_domain"]))
    data = refined["inputs"]
    curves = heat_curves(data)
    roster = [prior["target_law"],*prior["alternative_laws"]]
    bands = {law:[heat_intervals(x,radius,*curves[law],scale) for x in xs] for law in roster}
    designs = {arity:[d for d in combinations(range(len(xs)),arity) if all(xs[b]-xs[a]>=spacing for a,b in zip(d,d[1:]))]
               for arity in (2,3)}
    grid = {g:{k:grid_optimum(roster,bands,designs[k],Q(g),scale,k) for k in (2,3)} for g in plan["gain_halfwidths"]}
    alternative = plan["common_alternative"]
    poly = corner_polynomials(factor,fit,laws,data,roster[0],alternative,radius)
    plus,minus = [cover(domain,poly,sign,plan) for sign in (1,-1)]
    gain = 1-Q(plan["continuous_common_gain_halfwidth"])
    residual = Q(plan["independent_heat_error_per_read_J_mol"])
    lo,hi = gain*plus["upper_J_mol"]-2*residual, -gain*minus["upper_J_mol"]+2*residual
    need(lo <= hi,"a single common offset fits every nominal composition")
    common = {"alternative":alternative,"equal_gain":gain,"offset_difference_J_mol_bounds":[lo,hi],
              "one_offset_difference_J_mol":(lo+hi)/2,"upper_per_read_error_threshold_J_mol":gain*(plus["upper_J_mol"]+minus["upper_J_mol"])/4,
              "positive_orientation":plus,"negative_orientation":minus}
    return marker | {"nominal_compositions":xs,"quantized_heat_intervals":bands,"grid_optima":grid,"continuous_offset":common}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh three-read calorimetry study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned three-read method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    attempt = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(attempt,marker)
        claim(RESULT,build(*inputs,marker))
        print(digest(RESULT))
        return
    need(read(attempt) == marker and digest(RESULT) == args.study_sha256, "pinned three-read result")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == RESULT.read_bytes(), "byte-identical three-read replay")
        print(args.study_sha256)
    else:
        from audit_three_reads import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(RESULT),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
