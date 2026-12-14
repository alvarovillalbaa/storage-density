"""Certify threshold improvements from the entire composition span."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise
from math import ceil, isqrt, lcm
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("composition-path-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/composition-path-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0,str(PARENT))
import run_path as parent
from run_path import LOWER, OPEN, UNIFORM, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["parent_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["status"] ==
         receipt["independent_audit"]["status"] == "PASS", "accepted composition path evidence")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,want in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want,"confined verified dependency")
    old, peak, frozen = parent.bind()
    result = PARENT / "results/study.json"
    saved = read(result)
    need(read(parent.FREEZE) == frozen and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(result) == receipt["study_sha256"] and saved["freeze_sha256"] == receipt["freeze_sha256"],
         "same audited composition-path result")
    names = ("README.md","protocol.json","run_complete_path.py","audit_complete_path.py")
    method = {"study":plan["study"], "source_sha256":sources, "files_sha256":{n:digest(HERE/n) for n in names}}
    return plan, old, peak, saved, method


def mesh_for(m, plan, old):
    inherited_den, inherited, _ = parent.lattice(m,old)
    bins = plan["minimum_composition_bins"]
    den = lcm(inherited_den,(m/bins).denominator)
    divisions = [int(den*m*j/bins) for j in range(bins+1)]
    points = sorted({x*(den//inherited_den) for x in inherited} | set(divisions))
    return den, points, [points.index(x) for x in divisions]


def assess_minimum(best, band, first, slope, caps, pairs, widths, scale, constant):
    low, through = band
    offset = max(0,-min(caps[low:first]))
    numerator, denominator = constant.numerator,constant.denominator

    def area_on(j):
        a,b = pairs[j]
        return widths[j]*(isqrt((a+offset)*scale)+isqrt((b+offset)*scale))

    area = sum(area_on(j) for j in range(through,first))
    for i in range(first,len(caps)):
        if caps[i] < -offset:
            offset = -caps[i]
            area = sum(area_on(j) for j in range(through,i))
        if area:
            limit = (numerator*offset**2)//(denominator*area**2)+1
            if limit < best[i-first][0]:
                best[i-first] = (limit,slope,offset)
        area += area_on(i)


def certify_pair(m, w, inherited, plan, old):
    den, points, divisions = mesh_for(m,plan,old)
    bands = [(divisions[0],divisions[-1]), *pairwise(divisions)]
    first = divisions[-1]
    need([Q(u,den) for u in points[first:]] ==
         [Q(v,inherited["composition_denominator"]) for v in inherited["composition_ticks"]],
         "identical peak bins")
    scale, stiffness = old["lower_potential_units"], old["stiffness_units"]
    edges = parent.cell_edges(points,den,m,w,scale)
    widths = [v-u for u,v in pairwise(points)]
    constant = 2*Q(old["pi_upper"])**2*stiffness*den**2
    steps = old["slope_denominator"]*den
    best = [[(b["upper_ticks"],None,None) for b in inherited["bins"]] for _ in bands]
    for t in range(old["slope_min_ticks"],old["slope_max_ticks"]+1):
        line = [ceil(Q(t*(x-points[first])*scale,steps)) for x in points]
        pairs = [(a-u,b-v) for (a,b),u,v in zip(edges,line[:-1],line[1:],strict=True)]
        caps = list(map(min,pairs))
        for bounds,band in zip(best,bands,strict=True):
            assess_minimum(bounds,band,first,t,caps,pairs,widths,scale,constant)
    one_sided = max(row[0] for row in best[0])
    split = max(row[0] for band in best[1:] for row in band)
    return {"composition_denominator":den, "minimum_ticks":[points[i] for i in divisions],
            "peak_ticks":points[first:], "one_sided_bins":best[0], "split_bins":best[1:],
            "one_sided_stiffness":Q(one_sided,stiffness),
            "complete_span_stiffness":Q(min(split,one_sided),stiffness)}


def build(plan, old, peak, parent_result, marker):
    pairs, views, grid = {}, {}, []
    counts = Counter()
    for key, row in parent_result["pairs"].items():
        m,w = (Q(peak["proofs_by_pair"][key][k]) for k in ("lower_mean","interaction"))
        pairs[key] = certify_pair(m,w,row,plan,old)
    for key, row in parent_result["views"].items():
        pair = row["pair"]
        lo,hi = map(Q,row["free_critical_interval"])
        control = hi
        if pair is not None:
            control = min(control,pairs[pair]["one_sided_stiffness"])
            hi = min(hi,pairs[pair]["complete_span_stiffness"])
            need(lo < hi <= control,"retained lower witness below both upper bounds")
        views[key] = {"pair":pair,"free_critical_interval":[lo,hi],"periodic_critical_interval":[lo/4,hi/4],
                      "one_sided_free_upper":control}
    for row in parent_result["grid"]:
        next_row = row.copy()
        key,b = row["view_id"],Q(row["b"])
        for boundary,factor in (("free",1),("periodic",4)):
            tag = f"{boundary}_verdict"
            previous = Q(parent_result["views"][key]["free_critical_interval"][1])/factor
            hi = views[key]["free_critical_interval"][1]/factor
            need(row[tag] != LOWER or hi == previous or b < hi,"old competing profile retained")
            if hi < previous and b >= hi and row[tag] == OPEN:
                next_row[tag] = UNIFORM
                counts[f"{boundary}:new_uniform"] += 1
            counts[f"{boundary}:{next_row[tag]}"] += 1
        grid.append(next_row)
    need(len(pairs) == plan["expected_complementary_pairs"] and len(views) == plan["expected_views"]
         and len(grid) == plan["expected_grid_rows"],"retained scientific census")
    return marker | {"pairs":pairs,"views":views,"grid":grid,"counts":dict(counts)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(),"fresh complete span study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned complete span method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256,
              "parent_study_sha256":digest(PARENT / "results/study.json")}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first,marker)
        claim(STUDY,build(*inputs,marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256,"pinned complete span result")
    if args.action == "replay":
        need(STUDY.read_bytes() == encode(build(*inputs,marker)),"byte-identical complete span replay")
        print(args.study_sha256)
    else:
        from audit_complete_path import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(STUDY),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
