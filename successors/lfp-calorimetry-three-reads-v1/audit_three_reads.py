"""Certify grid bounds by offset elimination and verify continuum envelopes."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import ceil, comb, floor

from audit_calorimetry import bernstein
from audit_refined_gain import checked_curves
from run_three_reads import need


def quantized(poly, slope_error, x, r, scale):
    a,b = x-r,x+r
    uncertainty = lambda at: slope_error*at
    raw = [bernstein(poly,v,v) for v in (a,x,b)]
    samples = [(lo-uncertainty(v),hi+uncertainty(v)) for (lo,hi),v in zip(raw,(a,x,b),strict=True)]
    derivative = [tuple(k*v for v in col) for k,col in enumerate(poly) if k]
    monotone = bernstein(derivative,b,b)[0] > slope_error or bernstein(derivative,a,a)[1] < -slope_error
    if monotone:
        lo = min(samples[0][0],samples[2][0])
        hi = max(samples[0][1],samples[2][1])
    else:
        lo,hi = bernstein(poly,a,b)
        lo,hi = lo-uncertainty(b),hi+uncertainty(b)
    outward = [floor(scale*lo),ceil(scale*hi)]
    inward = [ceil(scale*min(hi for _,hi in samples)),floor(scale*max(lo for lo,_ in samples))]
    need(outward[0] <= inward[0] <= inward[1] <= outward[1], "certified quantized interval nesting")
    return [outward,inward]


def axis_interval(boxes, weights, gain):
    terms = [sorted(w*v for v in interval) for w,interval in zip(weights,boxes,strict=True)]
    lo,hi = map(sum,zip(*terms,strict=True))
    values = [q*g for q,g in product((lo,hi),(1-gain,1+gain))]
    return min(values),max(values)


def overlaps(target, other, gain, error_units):
    # Eliminate the offset, then eliminate the other hypothesis's gain.
    # The unknown gains are rescaled to [denominator - numerator, denominator + numerator].
    low,high = gain.denominator-gain.numerator,gain.denominator+gain.numerator
    slack = 4*error_units*gain.denominator
    rhs,den = slack.numerator,slack.denominator
    constraints = [(0,1,high),(0,-1,-low)]
    for (from_target,from_other),(to_target,to_other) in product(zip(target,other,strict=True),repeat=2):
        left = (from_target[0]-to_target[1])*den
        right = (to_other[0]-from_other[1])*den
        constraints.append((left,right,rhs))
    implied = [(a,c) for a,b,c in constraints if b == 0]
    positive = [(a,b,c) for a,b,c in constraints if b > 0]
    negative = [(a,b,c) for a,b,c in constraints if b < 0]
    implied.extend((b*x-y*a,b*z-y*c) for (a,b,c),(x,y,z) in product(positive,negative))
    lo_n,lo_d,hi_n,hi_d = low,1,high,1
    for coeff,bound in implied:
        if coeff < 0:
            if bound*lo_d < lo_n*coeff:
                lo_n,lo_d = -bound,-coeff
        elif coeff > 0:
            if bound*hi_d < hi_n*coeff:
                hi_n,hi_d = bound,coeff
        elif bound < 0:
            return False
        if lo_n*hi_d > hi_n*lo_d:
            return False
    return True


def check_grid(row,bands,designs,gain,scale,target):
    a,b = map(Q,row["per_read_error_supremum_J_mol"])
    indices = tuple(row["witness_grid_indices"])
    need(row["designs"] == len(designs) and indices in designs and 0 <= a <= b, "same feasible grid designs and valid bounds")
    axes = row["witness_normal_by_alternative"]
    need(set(axes) == set(bands)-{target}, "one witness normal for every alternative")
    verified = []
    for law,axis in axes.items():
        need(len(axis) == len(indices)-1 and any(axis), "nonzero offset-free witness axis")
        weights = [-sum(axis),*axis]
        l,h = axis_interval([bands[target][i][0] for i in indices],weights,gain)
        u,v = axis_interval([bands[law][i][0] for i in indices],weights,gain)
        verified.append(max(Q(0),l-v,u-h)/(2*scale*sum(abs(w) for w in weights)))
    need(min(verified) == a, "attaining grid witness normal and threshold")
    for design in designs:
        first = [bands[target][i][1] for i in design]
        need(any(overlaps(first,[bands[law][i][1] for i in design],gain,b*scale) for law in axes),
             "independent gain elimination excludes a better grid design")


def signed_polys(radius,base,factor,laws,refined,target,other,sign):
    # Build weights on the two calibrated curves and combine the shared coefficient first.
    reference = [(Q(0),Q(0)),(Q(0),Q(0)),*[tuple(factor*Q(x) for x in row) for row in base],(Q(0),Q(0))]
    constants = {law:[Q(0),Q(0),*(-factor*Q(v)/(k*(k-1)) for k,v in enumerate(laws[law]["excess_curvature"],2))]
                 for law in (target,other)}
    if sign < 0:
        target,other = other,target
    slopes = {law:tuple(map(Q,refined[law]["enthalpy_slope_J_mol"])) for law in (target,other)}
    curves = []
    for u,v in product((-radius,Q(0),radius),repeat=2):
        output = []
        for j in range(len(reference)):
            coeff = [Q(0),Q(0)]
            for k in range(j,len(reference)):
                c,t = comb(k,j)*u**(k-j),comb(k,j)*v**(k-j)
                uncertain = sorted((c-t)*w for w in reference[k])
                fixed = c*constants[target][k]-t*constants[other][k]
                coeff = [x+y+fixed for x,y in zip(coeff,uncertain,strict=True)]
            if j < 2:
                p,q = (u,v) if j == 0 else (1,1)
                extra = [sorted(-p*x for x in slopes[target]),sorted(q*x for x in slopes[other])]
                coeff = [sum(col) for col in zip(coeff,*extra,strict=True)]
            output.append(coeff)
        curves.append(output)
    return curves


def check_cover(row,curves,domain,plan):
    tiles = row["tiles"]
    codes = sorted(tiles)
    need(codes and all(set(p) <= {"0","1"} for p in codes) and all(not b.startswith(a) for a,b in zip(codes,codes[1:]))
         and sum(Q(1,2**len(p)) for p in codes) == 1, "complete nonoverlapping continuum cover")
    need(2*len(codes)-1 == row["cells_examined"] <= plan["maximum_cover_cells_per_orientation"], "registered continuum cover budget")
    a,b = domain
    for code,value in tiles.items():
        i = int(code or "0",2)
        step = (b-a)/2**len(code)
        lo,hi = a+i*step,a+(i+1)*step
        need(min(bernstein(poly,lo,hi)[1] for poly in curves) == Q(value), "rechecked continuous signed upper enclosure")
    p = Q(row["nominal_witness"])
    lower,upper = Q(row["corner_point_lower_J_mol"]),Q(row["upper_J_mol"])
    need(a <= p <= b and lower == min(bernstein(poly,p,p)[0] for poly in curves)
         and upper == max(map(Q,tiles.values())) >= lower, "same global corner-envelope bounds")
    return upper,len(codes)


def audit(plan,prior,factor,delta,fit,laws,source,refined,saved,marker):
    need(all(saved[k]==v for k,v in marker.items()),"same three-read experiment marker")
    curves,_ = checked_curves(prior,factor,delta,fit,laws,source["inputs"],refined["inputs"])
    radius = Q(plan["composition_halfwidth"])
    scale = plan["heat_range_quantization_per_J_mol"]
    domain = tuple(map(Q,prior["nominal_composition_domain"]))
    a,b = domain
    step = Q(plan["nominal_composition_step"])
    xs = sorted(set(map(Q,plan["supplementary_compositions"])) | {a+i*step for i in range(int((b-a)/step)+1)})
    need(xs == list(map(Q,saved["nominal_compositions"])), "same nominal composition grid")
    bands = {law:[quantized(poly,w,x,radius,scale) for x in xs] for law,(poly,w) in curves.items()}
    need(bands == saved["quantized_heat_intervals"], "independently checked inner and outer heat intervals")
    spacing = Q(prior["minimum_nominal_pair_spacing"])
    designs = {str(k):[d for d in combinations(range(len(xs)),k) if all(xs[j]-xs[i]>=spacing for i,j in zip(d,d[1:]))] for k in (2,3)}
    target,alternative = prior["target_law"],plan["common_alternative"]
    grid = saved["grid_optima"]
    need(set(grid) == set(plan["gain_halfwidths"]), "complete registered gain sweep")
    counts = Counter()
    for gain,arms in grid.items():
        need(arms.keys() == designs.keys(), "same pairs and triples in each gain comparison")
        for key,row in arms.items():
            check_grid(row,bands,designs[key],Q(gain),scale,target)
            counts["grid_design_upper_checks"] += len(designs[key])

    cell = saved["continuous_offset"]
    gain = 1-Q(plan["continuous_common_gain_halfwidth"])
    need(Q(cell["equal_gain"]) == gain and cell["alternative"] == alternative, "registered continuum ambiguity opponent and common gain")
    ends = []
    for name,sign in (("positive_orientation",1),("negative_orientation",-1)):
        poly = signed_polys(radius,fit["coefficients"],factor,laws,refined["inputs"],target,alternative,sign)
        extreme,leaves = check_cover(cell[name],poly,domain,plan)
        ends.append(extreme)
        counts["continuous_cover_leaves"] += leaves
    error = Q(plan["independent_heat_error_per_read_J_mol"])
    low,high = gain*ends[0]-2*error,-gain*ends[1]+2*error
    need([low,high] == list(map(Q,cell["offset_difference_J_mol_bounds"])) and low <= Q(cell["one_offset_difference_J_mol"]) <= high,
         "a single offset difference fits the whole continuous composition domain")
    need(gain*sum(ends)/4 == Q(cell["upper_per_read_error_threshold_J_mol"]) <= error, "certified independent per-read error ceiling for any number of samples")
    return {"status":"PASS", "laws_checked":len(curves), "nominal_compositions":len(xs),
            "pair_designs":len(designs["2"]), "triple_designs":len(designs["3"]), "counts":dict(counts)}
