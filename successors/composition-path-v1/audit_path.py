"""Check every continuum bin, then re-join the verified predecessor roles."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import isqrt

from audit_peak import ln, pi_limit
from run_path import LOWER, OPEN, UNIFORM, need


@lru_cache(maxsize=2048)
def bulk(x, w):
    a, b = ln(x), ln(1-x)
    term = w*x*(1-x)
    return tuple(x*u+(1-x)*v+term for u, v in zip(a, b, strict=True))


def brackets(x, y, w, top, scale):
    mid = (x+y)/2
    native = bulk(mid, w)[0] - top
    derivative = [v + w*(1-2*mid) for v in ln(mid/(1-mid))]
    return tuple(Q((scale*(native + rate*(point-mid) - (w-2)*(point-mid)**2)).__floor__(), scale)
                 for point, rate in ((x, derivative[1]), (y, derivative[0])))


def check_pair(plan, row, inherited):
    m, w = Q(inherited["lower_mean"]), Q(inherited["interaction"])
    den, ticks = row["composition_denominator"], row["composition_ticks"]
    n = plan["regular_lattice_denominator"]
    scale, stiffness = plan["lower_potential_units"], plan["stiffness_units"]
    pi = Q(plan["pi_upper"])
    mesh = sorted({m, *(Q(i, n) for i in range(n+1)),
                   *(x for j in range(1, plan["dyadic_endpoint_refinement"]+1) for x in (Q(1, 2**j), 1-Q(1, 2**j)))})
    above = mesh[mesh.index(m):]
    need(above == [Q(x, den) for x in ticks] and above[-1] == 1, "complete composition bins")
    mlogs = ln(m)[1], ln(1-m)[1]
    top = bulk(m, w)[1]
    enclosure = [brackets(a, b, w, top, scale**2) for a, b in pairwise(mesh)]
    cells_by_slope = {}
    counts = Counter()
    for (p, q), match in zip(pairwise(above), row["bins"], strict=True):
        technique = match["certificate"]
        bound = Q(match["upper_ticks"], stiffness)
        if technique == "affine_potential":
            slope = match["slope_ticks"]
            need(plan["slope_min_ticks"] <= slope <= plan["slope_max_ticks"], "registered affine slopes")
            if slope not in cells_by_slope:
                t = Q(slope, plan["slope_denominator"])
                cells_by_slope[slope] = [(scale*min(f-t*(a-m), g-t*(b-m))).__floor__()
                                         for (f, g), (a, b) in zip(enclosure, pairwise(mesh), strict=True)]
            cells = cells_by_slope[slope]
            lo, hi = mesh.index(m), mesh.index(q)
            offset = max(0, -min(cells[:hi]))
            integral = sum((mesh[j+1]-mesh[j])*Q(isqrt((cells[j]+offset)*scale), scale)
                           for j in range(lo, hi-1))
            need(integral > 0 and 2*bound*integral**2 > (pi*Q(offset, scale))**2,
                 "strict transition-energy certificate")
        else:
            r = min(q, 1-m)
            relative = r*(ln(r)[0]-mlogs[0]) + (1-r)*(ln(1-r)[0]-mlogs[1])
            h = max(0, 2*w - 2*relative/(r-m)**2)
            if technique == "gradient_variance":
                need(p >= 3*m/2 and bound*4*p**3 > pi*pi*h*9*m*m*(p-m), "strict gradient-variance certificate")
            else:
                need(technique == "poincare" and bound > h, "strict Poincare certificate")
        counts[technique] += 1
    b = max(Q(x["upper_ticks"], stiffness) for x in row["bins"])
    need(b == Q(row["sufficient_stiffness"]), "sufficient stiffness covers the complete interval")
    return counts, b


def audit(plan, parent, saved, marker):
    need(all(saved[k] == value for k, value in marker.items()), "literal frozen identity")
    need(Q(plan["pi_upper"]) > pi_limit(), "upper enclosure of pi by alternate arctangent series")
    need(saved["pairs"].keys() == parent["proofs_by_pair"].keys(), "complete complementary pair roster")
    counts, bounds, views = Counter(), {}, {}
    for key, card in saved["pairs"].items():
        tallied, bounds[key] = check_pair(plan, card, parent["proofs_by_pair"][key])
        counts.update(tallied)
    need(saved["views"].keys() == parent["views"].keys(), "complete original threshold views")
    for key, view in parent["views"].items():
        lo, hi = map(Q, view["free_critical_interval"])
        family = view["pair"]
        if family is not None:
            need(bounds[family] > lo, "same earlier lower witness")
            hi = min(hi, bounds[family])
        card = saved["views"][key]
        need(card["pair"] == family and list(map(Q, card["free_critical_interval"])) == [lo, hi]
             and list(map(Q, card["periodic_critical_interval"])) == [lo/4, hi/4], "exact free and periodic bracket")
        views[key] = hi
    for old, new in zip(parent["grid"], saved["grid"], strict=True):
        key, b = old["view_id"], Q(old["b"])
        need((old["view_id"], old["b"], old["case_id"]) == (new["view_id"], new["b"], new["case_id"]),
             "identical source grid role")
        for boundary, factor in (("free", 1), ("periodic", 4)):
            tag = f"{boundary}_verdict"
            hi = views[key]/factor
            old_hi = Q(parent["views"][key][f"{boundary}_critical_interval"][1])
            want = old[tag]
            if hi < old_hi and hi <= b:
                need(want != LOWER, "strict certificate cannot contain an old witness")
                want = UNIFORM
            need(new[tag] == want, "exact grid classification at a sufficient stiffness")
            if want != old[tag]:
                counts[f"{boundary}:new_uniform"] += 1
            counts[f"{boundary}:{want}"] += 1
    need(dict(counts) == saved["counts"], "exact proof and verdict tallies")
    return {"status": "PASS", "views": len(views), "grid_rows_per_boundary": len(saved["grid"]),
            "complementary_pairs": len(bounds), "verified_bins_by_certificate": {
                kind: counts[kind] for kind in ("poincare", "gradient_variance", "affine_potential")}}
