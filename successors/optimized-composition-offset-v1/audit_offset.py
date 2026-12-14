"""Verify exact bound certificates, rectangle coverage and the final grid."""

from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import isqrt

from run_offset import LOWER, OPEN, UNIFORM, need
from audit_path import brackets, bulk, pi_limit


def mean_root(left,right):
    if left == right:
        return left
    return 2*(right**3-left**3)//(3*(right**2-left**2))


def check_target(plan, prior, old, view, bins, row, stiffness):
    m,w = (Q(view[k]) for k in ("lower_mean","interaction"))
    resolution,scale = old["stiffness_units"],old["lower_potential_units"]
    denominator = bins["composition_denominator"]
    stride = 2**plan["maximum_rectangle_splits_per_path"]
    denominator *= stride
    minima = [x*stride for x in bins["minimum_ticks"]]
    peaks = [x*stride for x in bins["peak_ticks"]]
    mesh = sorted({*(Q(i,old["regular_lattice_denominator"]) for i in range(old["regular_lattice_denominator"]+1)),
                   *(Q(x,denominator) for x in minima),
                   *(v for j in range(1,old["dyadic_endpoint_refinement"]+1) for v in (Q(1,2**j),1-Q(1,2**j)))})
    need(all((x*denominator).denominator == 1 for x in mesh),"registered composition denominator")
    points = [int(x*denominator) for x in mesh]
    need(points[points.index(int(m*denominator)):] == peaks
         and [Q(n,denominator) for n in minima] == [m*i/prior["minimum_composition_bins"] for i in range(len(minima))],
         "both inherited extrema covers")
    need(len(minima) == prior["minimum_composition_bins"]+1,"full minimum-bin census")
    top = bulk(m,w)[1]
    enclosure = [brackets(a,b,w,top,scale**2) for a,b in pairwise(mesh)]
    pi = Q(old["pi_upper"])
    control = bins["one_sided_bins"]
    outstanding = {}
    hints = []
    for i,group in enumerate(bins["split_bins"]):
        for j,(entry,one) in enumerate(zip(group,control,strict=True)):
            tick = min(entry[0],one[0])
            if tick > stiffness*resolution:
                outstanding[i,j] = tick
                if entry[1] is not None:
                    hints.append(entry[1])
    ordered = sorted(outstanding,key=lambda ij:(-outstanding[ij],*ij))
    margin = plan["slope_margin_predecessor_ticks"]
    subdivisions = plan["slope_subdivisions"]
    slope_floor,slope_ceiling = (min(hints)-margin)*subdivisions,(max(hints)+margin)*subdivisions
    counts = Counter()

    @lru_cache(maxsize=None)
    def endpoint_lower(slope):
        t = Q(slope,subdivisions*old["slope_denominator"])
        return [((scale*(u-t*(a-m))).__floor__(),(scale*(v-t*(b-m))).__floor__())
                for (u,v),(a,b) in zip(enclosure,pairwise(mesh),strict=True)]

    def panels(lo,hi,slope):
        lower = endpoint_lower(slope)
        for i in range(bisect_right(points,lo)-1,bisect_left(points,hi)):
            a,b = points[i:i+2]
            start,end = max(lo,a),min(hi,b)
            left,right = lower[i]
            def at(x):
                return ((b-x)*left+(x-a)*right)//(b-a)
            yield end-start,at(start),at(end)

    def verify_node(box, proof, depth):
        a,d,p,q = box
        if "children" in proof:
            need(depth > 0 and len(proof["children"]) in (1,2),"bounded proof subdivision")
            if d-a >= q-p:
                middle = (a+d)//2
                parts = (a,middle,p,q),(middle,d,p,q)
            else:
                middle = (p+q)//2
                parts = (a,d,p,middle),(a,d,middle,q)
            result = [verify_node(child,card,depth-1) for child,card in zip(parts,proof["children"])]
            need(len(result) == 1 and not result[0] or len(result) == 2 and result[0],"left-to-right cover or first failure")
            status = len(result) == 2 and all(result)
            need(proof["status"] == ("certified" if status else "unresolved"),"joint cover state")
            return status
        if proof["status"] == "unresolved":
            need(depth == 0,"unresolved box retains registered split limit")
            counts["open_leaf"] += 1
            return False
        need(proof["status"] == "certified","known proof status")
        t,A,floor = (proof[k] for k in ("slope_ticks","offset_ticks","initial_offset_ticks"))
        need(slope_floor <= t <= slope_ceiling and A >= floor >= 0 and p > d,
             "registered tilt, offset and nonempty crossed span")
        need(all(min(x,y)+floor >= 0 for _,x,y in panels(a,q,t)),"initial shifted potential is nonnegative")
        area = sum(width*mean_root(isqrt(scale*(x+A)),isqrt(scale*(y+A))) for width,x,y in panels(d,p,t))
        need(2*stiffness*area**2 > (pi*A*denominator)**2,"strict positivity on this entire box")
        counts["strict_leaf"] += 1
        counts["increased_offset_leaf"] += A > floor
        return True

    boxes = row["attempted_boxes"]
    need(0 < len(boxes) <= len(ordered) and row["remaining_boxes"] == len(ordered)-len(boxes),"attempted prefix census")
    statuses = []
    for (i,j),box in zip(ordered,boxes):
        need(box["root_indices"] == [i,j],"same worst-first root order")
        statuses.append(verify_node((minima[i],minima[i+1],peaks[j],peaks[j+1]),box["proof"],
                                    plan["maximum_rectangle_splits_per_path"]))
    need(all(statuses[:-1]) and (not statuses[-1] or len(statuses) == len(ordered)),"stop after first open box")
    need(row["status"] == ("certified" if all(statuses) else "unresolved"),"target proof state")
    counts["attempted_roots"] += len(boxes)
    return counts


def audit(plan, prior, old, peak, earlier, result, marker):
    need(all(result[k] == v for k,v in marker.items()),"literal frozen identity")
    need(Q(old["pi_upper"]) > pi_limit(),"independent upper enclosure of pi")
    cases = {}
    for row in earlier["grid"]:
        for mode in ("free","periodic"):
            if row[f"{mode}_verdict"] == OPEN:
                pair = earlier["views"][row["view_id"]]["pair"]
                edge = Q(row["b"]) if mode == "free" else 4*Q(row["b"])
                cases.setdefault((pair,edge),[]).append([row["case_id"],mode])
    need(len(cases) == plan["expected_canonical_targets"]
         and sum(map(len,cases.values())) == plan["expected_open_grid_cases"],"all original open grid cases")
    tally,upper = Counter(),{}
    for (pair,b),row in zip(sorted(cases),result["targets"],strict=True):
        need(row["pair"] == pair and Q(row["free_equivalent_stiffness"]) == b and row["roles"] == cases[pair,b],
             "all complementary and periodic roles retained")
        tally.update(check_target(plan,prior,old,peak["proofs_by_pair"][pair],earlier["pairs"][pair],row,b))
        if row["status"] == "certified":
            upper[pair] = min(upper.get(pair,b),b)
            tally["certified_targets"] += 1
    need({k:Q(v) for k,v in result["certified_free_upper_by_pair"].items()} == upper,"exact sufficient stiffnesses")
    for old_row,new in zip(earlier["grid"],result["grid"],strict=True):
        need(all(old_row[k] == new[k] for k in ("case_id","view_id","b")),"same frozen grid role")
        view = earlier["views"][old_row["view_id"]]
        pair = view["pair"]
        for mode,factor in (("free",1),("periodic",4)):
            tag = f"{mode}_verdict"
            want = old_row[tag]
            if pair in upper:
                need(Q(view["free_critical_interval"][0]) < upper[pair],"retained lower-energy bound")
                if Q(old_row["b"])*factor >= upper[pair]:
                    need(want != LOWER,"no contradiction with a competing profile")
                    if want == OPEN:
                        tally[f"{mode}_resolved"] += 1
                    want = UNIFORM
            need(new[tag] == want,"grid verdict matches the proof")
    return {"status":"PASS","verified":dict(tally),"targets":len(cases),"grid_rows_per_boundary":len(result["grid"])}
