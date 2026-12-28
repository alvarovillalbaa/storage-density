"""Rebuild both composition covers using independent potential enclosures."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import isqrt

from run_complete_path import LOWER, OPEN, UNIFORM, need
from audit_path import brackets, bulk, pi_limit


def verify_pair(plan, old, view, prior, row):
    m,w = (Q(view[k]) for k in ("lower_mean","interaction"))
    n,d = old["regular_lattice_denominator"],old["dyadic_endpoint_refinement"]
    count = plan["minimum_composition_bins"]
    divisions = [m*j/count for j in range(count+1)]
    points = sorted({*(Q(i,n) for i in range(n+1)),*divisions,
                     *(z for j in range(1,d+1) for z in (Q(1,2**j),1-Q(1,2**j)))})
    den = row["composition_denominator"]
    mean = points.index(m)
    markers = [points.index(z) for z in divisions]
    need([Q(v,den) for v in row["minimum_ticks"]] == divisions and
         [Q(v,den) for v in row["peak_ticks"]] == points[mean:] and
         points[mean:] == [Q(x,prior["composition_denominator"]) for x in prior["composition_ticks"]],
         "both covers match their registered bounds")
    scale,resolution = old["lower_potential_units"],old["stiffness_units"]
    pi = Q(old["pi_upper"])
    top = bulk(m,w)[1]
    edges = [brackets(a,b,w,top,scale**2) for a,b in pairwise(points)]
    widths = [(b-a)*den for a,b in pairwise(points)]
    need(all(w.denominator == 1 for w in widths),"exact composition denominators")
    widths = [int(w) for w in widths]

    @lru_cache(maxsize=None)
    def endpoints(slope):
        t = Q(slope,old["slope_denominator"])
        return tuple(((scale*(f-t*(a-m))).__floor__(),(scale*(g-t*(b-m))).__floor__())
                     for (f,g),(a,b) in zip(edges,pairwise(points),strict=True))

    @lru_cache(maxsize=256)
    def root_prefix(slope, offset):
        prefix = [0]
        for width,(a,b) in zip(widths,endpoints(slope),strict=True):
            root_a = isqrt(max(0,(a+offset)*scale))
            root_b = isqrt(max(0,(b+offset)*scale))
            prefix.append(prefix[-1]+width*(root_a+root_b))
        return prefix

    caps = {}
    bins = [(markers[0],mean),*pairwise(markers)]
    maximums,verified = [],Counter()
    constant = 2*pi*pi*resolution*den**2
    for (a,d), group in zip(bins,[row["one_sided_bins"],*row["split_bins"]],strict=True):
        label = "one_sided" if a == 0 and d == mean else "split_minima"
        for p,(card,inherited) in enumerate(zip(group,prior["bins"],strict=True),start=mean):
            tick,slope,offset = card
            old_tick = inherited["upper_ticks"]
            if slope is None:
                need(tick == old_tick and offset is None,"inherited certificate applies to the whole peak bin")
                verified[f"{label}:inherited"] += 1
                continue
            need(0 < tick < old_tick and old["slope_min_ticks"] <= slope <= old["slope_max_ticks"]
                 and offset >= 0,"registered refinement")
            if slope not in caps:
                caps[slope] = tuple(map(min,endpoints(slope)))
            need(min(caps[slope][a:p+1])+offset >= 0,"shifted potential nonnegative on the attained span")
            prefix = root_prefix(slope,offset)
            area = prefix[p]-prefix[d]
            need(area > 0 and tick*area**2 > constant*offset**2,
                 "strict full span certificate using the chord enclosure")
            verified[f"{label}:full_span"] += 1
        maximums.append(max(tick for tick,_,_ in group))
    control,upper = Q(maximums[0],resolution),Q(min(maximums[0],max(maximums[1:])),resolution)
    need(Q(row["one_sided_stiffness"]) == control and Q(row["complete_span_stiffness"]) == upper,
         "uniform sufficiency across both extrema covers")
    return control,upper,verified


def audit(plan, old, peak, earlier, result, marker):
    need(all(result[k] == v for k,v in marker.items()),"literal frozen identity")
    need(Q(old["pi_upper"]) > pi_limit(),"independent upper enclosure of pi")
    need(result["pairs"].keys() == earlier["pairs"].keys() and len(result["pairs"]) == plan["expected_complementary_pairs"],
         "complete complementary pair roster")
    pairs,verified = {},Counter()
    for key,row in result["pairs"].items():
        control,upper,count = verify_pair(plan,old,peak["proofs_by_pair"][key],earlier["pairs"][key],row)
        pairs[key] = control,upper
        verified.update(count)
    views = {}
    need(result["views"].keys() == earlier["views"].keys() and len(result["views"]) == plan["expected_views"],
         "same threshold views")
    for key,view in earlier["views"].items():
        pair = view["pair"]
        lo,hi = map(Q,view["free_critical_interval"])
        control,upper = pairs.get(pair,(hi,hi))
        control,upper = min(hi,control),min(hi,upper)
        row = result["views"][key]
        need(row["pair"] == pair and lo <= upper <= control and (pair is None or lo < upper)
             and Q(row["one_sided_free_upper"]) == control
             and list(map(Q,row["free_critical_interval"])) == [lo,upper]
             and list(map(Q,row["periodic_critical_interval"])) == [lo/4,upper/4],"same lower witnesses and exact scaling")
        views[key] = hi,upper
    counts = Counter()
    need(len(result["grid"]) == plan["expected_grid_rows"],"retained grid size")
    for old_row,new in zip(earlier["grid"],result["grid"],strict=True):
        need(all(old_row[k] == new[k] for k in ("case_id","view_id","b")),"same frozen grid role")
        old_bound,new_bound = views[old_row["view_id"]]
        b = Q(new["b"])
        for boundary,factor in (("free",1),("periodic",4)):
            tag = f"{boundary}_verdict"
            want = old_row[tag]
            if new_bound < old_bound and b*factor >= new_bound:
                need(want != LOWER,"no conflict with a lower-energy profile")
                want = UNIFORM
            need(new[tag] == want,"grid verdict by exact threshold")
            if want != old_row[tag]:
                counts[f"{boundary}:new_uniform"] += 1
            counts[f"{boundary}:{want}"] += 1
    need(dict(counts) == result["counts"],"exact verdict tallies")
    return {"status":"PASS","verified_cells":dict(verified),"complementary_pairs":len(pairs),
            "views":len(views),"grid_rows_per_boundary":len(result["grid"])}
