"""Recheck unresolved coexistence at fixed stiffness using shifted potentials."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise
from math import ceil, isqrt, sqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("complete-composition-path-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/complete-composition-path-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_complete_path as span
from run_complete_path import LOWER, OPEN, UNIFORM, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["parent_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["status"] ==
         receipt["independent_audit"]["status"] == "PASS","accepted full-span evidence")
    paths = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,want in paths.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want,"confined verified dependency")
    prior, method, peak, _, frozen = span.bind()
    result = read(span.STUDY)
    need(read(span.FREEZE) == frozen and digest(span.FREEZE) == receipt["freeze_sha256"]
         and digest(span.STUDY) == receipt["study_sha256"] and result["freeze_sha256"] == receipt["freeze_sha256"],
         "same audited full-span result")
    names = ("README.md","protocol.json","run_offset.py","audit_offset.py")
    marker = {"study":plan["study"],"source_sha256":paths,"files_sha256":{n:digest(HERE/n) for n in names}}
    return plan,prior,method,peak,result,marker


def candidates(rows, target, ticks):
    entries = []
    for i,cells in enumerate(rows["split_bins"]):
        for j,(row,control) in enumerate(zip(cells,rows["one_sided_bins"],strict=True)):
            critical = min(row[0],control[0])
            if Q(critical,ticks) > target:
                entries.append((critical,i,j,row[1]))
    return sorted(entries,key=lambda r:(-r[0],r[1],r[2]))


def cuts(points, left, right):
    return [(i,max(left,points[i]),min(right,points[i+1]))
            for i in range(bisect_right(points,left)-1,bisect_left(points,right))]


def restrict(endpoints, points, spans):
    result = []
    for i,left,right in spans:
        x,y = points[i:i+2]
        a,b = endpoints[i]
        gap = y-x
        result.append((right-left,a+(b-a)*(left-x)//gap,a+(b-a)*(right-x)//gap))
    return result


def panel_root_mean(a, b):
    return 2*(a*a+a*b+b*b)//(3*(a+b)) if a+b else 0


def integral_ticks(panels, offset, scale):
    return sum(width*panel_root_mean(isqrt((a+offset)*scale),isqrt((b+offset)*scale))
               for width,a,b in panels)


def trial_offset(panels, floor, scale, den, stiffness, pi, steps):
    gain = sqrt(2*float(stiffness))/float(pi)
    normalized = [(width/den,a,b) for width,a,b in panels]

    def increasing(offset):
        derivative = 0.0
        for width,a,b in normalized:
            total = sqrt((a+offset)/scale)+sqrt((b+offset)/scale)
            if total == 0:
                return True
            derivative += width/total
        return gain*derivative > 1

    if not increasing(floor):
        return floor
    lo,hi = floor,floor+ceil(stiffness*scale)
    for _ in range(steps):
        mid = (lo+hi)//2
        if increasing(mid):
            lo = mid
        else:
            hi = mid
    return hi


def divide(box):
    a,d,p,q = box
    if d-a >= q-p:
        c = (a+d)//2
        return (a,c,p,q),(c,d,p,q)
    c = (p+q)//2
    return (a,d,p,c),(a,d,c,q)


def search(plan, prior, old, view, rows, b):
    m,w = (Q(view[k]) for k in ("lower_mean","interaction"))
    den, original, _ = span.mesh_for(m,prior,old)
    scale,resolution = old["lower_potential_units"],old["stiffness_units"]
    unresolved = candidates(rows,b,resolution)
    directions = sorted({t for _,_,_,t in unresolved if t is not None})
    need(directions and den == rows["composition_denominator"],"registered slopes and composition cover")
    subdivisions = plan["slope_subdivisions"]
    margin = plan["slope_margin_predecessor_ticks"]
    slope_min = (directions[0]-margin)*subdivisions
    slope_max = (directions[-1]+margin)*subdivisions
    default = directions[len(directions)//2]*subdivisions
    slope_den = subdivisions*old["slope_denominator"]
    depth = plan["maximum_rectangle_splits_per_path"]
    base = 2**depth
    den *= base
    points = [x*base for x in original]
    means = [x*base for x in rows["minimum_ticks"]]
    peaks = [x*base for x in rows["peak_ticks"]]
    pi = Q(old["pi_upper"])
    curvature = span.parent.cell_edges(points,den,m,w,scale)

    @lru_cache(maxsize=None)
    def endpoint_floors(slope):
        t = Q(slope,slope_den)
        tilt = [ceil(scale*t*(Q(x,den)-m)) for x in points]
        return [(a-u,c-v) for (a,c),(u,v) in zip(curvature,pairwise(tilt),strict=True)]

    def cover(box, slopes, remaining):
        a,d,p,q = box
        if p > d:
            domain, route = cuts(points,a,q),cuts(points,d,p)
            for slope in slopes:
                edges = endpoint_floors(slope)
                floor = max(0,-min(min(u,v) for _,u,v in restrict(edges,points,domain)))
                panels = restrict(edges,points,route)
                area = integral_ticks(panels,floor,scale)
                if 2*b*area**2 > (pi*floor*den)**2:
                    return {"status":"certified","slope_ticks":slope,"offset_ticks":floor,"initial_offset_ticks":floor}
                offset = trial_offset(panels,floor,scale,den,b,pi,plan["offset_search_steps"])
                if offset > floor and 2*b*integral_ticks(panels,offset,scale)**2 > (pi*offset*den)**2:
                    return {"status":"certified","slope_ticks":slope,"offset_ticks":offset,"initial_offset_ticks":floor}
        if not remaining:
            return {"status":"unresolved"}
        completed = []
        for child in divide(box):
            hit = cover(child,slopes,remaining-1)
            completed.append(hit)
            if hit["status"] != "certified":
                break
        status = "certified" if len(completed) == 2 and completed[-1]["status"] == "certified" else "unresolved"
        return {"status":status,"children":completed}

    completed = []
    for _,i,j,hint in unresolved:
        anchor = default if hint is None else hint*subdivisions
        slopes = sorted(range(slope_min,slope_max+1),key=lambda t:(abs(t-anchor),t))
        proof = cover((means[i],means[i+1],peaks[j],peaks[j+1]),slopes,depth)
        completed.append({"root_indices":[i,j],"proof":proof})
        if proof["status"] != "certified":
            break
    status = "certified" if len(completed) == len(unresolved) and completed[-1]["proof"]["status"] == "certified" else "unresolved"
    return {"status":status,"remaining_boxes":len(unresolved)-len(completed),"attempted_boxes":completed}


def enumerate_targets(earlier):
    targets = {}
    for row in earlier["grid"]:
        pair = earlier["views"][row["view_id"]]["pair"]
        for mode,factor in (("free",1),("periodic",4)):
            if row[f"{mode}_verdict"] == OPEN:
                targets.setdefault((pair,factor*Q(row["b"])),[]).append((row["case_id"],mode))
    return targets


def build(plan, prior, old, peak, earlier, marker):
    targets = enumerate_targets(earlier)
    need(len(targets) == plan["expected_canonical_targets"]
         and sum(map(len,targets.values())) == plan["expected_open_grid_cases"],"full open grid census")
    rows = []
    for (pair,b),roles in sorted(targets.items()):
        proof = search(plan,prior,old,peak["proofs_by_pair"][pair],earlier["pairs"][pair],b)
        rows.append({"pair":pair,"free_equivalent_stiffness":b,"roles":roles,**proof})
    upper = {}
    for row in rows:
        if row["status"] == "certified":
            pair,b = row["pair"],row["free_equivalent_stiffness"]
            upper[pair] = min(upper.get(pair,b),b)
    grid = []
    for source in earlier["grid"]:
        row = source.copy()
        view = earlier["views"][row["view_id"]]
        pair = view["pair"]
        if pair in upper:
            need(Q(view["free_critical_interval"][0]) < upper[pair],"previous lower witness retained")
            for mode,factor in (("free",1),("periodic",4)):
                tag = f"{mode}_verdict"
                if factor*Q(row["b"]) >= upper[pair]:
                    need(row[tag] != LOWER,"no conflict with a retained competitor")
                    row[tag] = UNIFORM
        grid.append(row)
    return marker | {"targets":rows,"certified_free_upper_by_pair":upper,"grid":grid}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(),"fresh optimized offset study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned optimized offset method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256,"parent_study_sha256":digest(span.STUDY)}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first,marker)
        claim(STUDY,build(*inputs,marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256,"pinned optimized offset result")
    if args.action == "replay":
        need(STUDY.read_bytes() == encode(build(*inputs,marker)),"byte-identical optimized offset replay")
        print(args.study_sha256)
    else:
        from audit_offset import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(STUDY),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
