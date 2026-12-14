"""Certify short-window current mismatch subject to exact half-window agreement."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import pairwise
from math import ceil
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
FRONTIER = HERE.with_name("hakadi-charge-count-frontier-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-count-frontier-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(FRONTIER))
import run_count_frontier as prior
from run_count_frontier import (LiteralMeans, MICRO, MeanMarks, Trace, allowed_starts, claim, digest, emit,
                                literal_starts, need, phase, read, source_phase)
from run_half_window import (Half, continuity, eligible_pairs, half_range, inverse, value)
from run_matched_mean import I_SCALE


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["count_frontier_receipt_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified count and half-window anchor")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,_,_,halves,method = prior.bind()
    before = FRONTIER/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same exact half-window count result")
    files = ("protocol.json","README.md","run_quarters.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,halves,read(before),freeze


class QuarterPiece(NamedTuple):
    base: tuple
    half: tuple
    quarters: tuple


def span_range(model, a, b, span, literal):
    x,y = value(model,a,span,literal),value(model,b,span,literal)
    possible = [x,y]
    if literal:
        middle = value(model,Q(a+b,2),span,True)
        quadratic = 2*(x+y-2*middle)
        slope = y-x-quadratic
        if quadratic and 0<(p := -slope/(2*quadratic))<1:
            possible.append(x+p*(slope+p*quadratic))
    else:
        slopes = [Q(model.current_at(t+span)[1]-model.current_at(t)[1],span*I_SCALE) for t in (a,b)]
        if slopes[0]*slopes[1]<0:
            possible.append(x-Q(b-a,2)*slopes[0]**2/(slopes[1]-slopes[0]))
    return min(possible),max(possible)


def bounds(trace,base,literal):
    model = trace.model
    span = model.window//4
    a,b = base.start,base.stop
    return QuarterPiece(base,half_range(model,a,b,literal),
                        tuple(span_range(model,a+i*span,b+i*span,span,literal) for i in range(4)))


def preparation(traces,cap,target,domains,literal):
    raw = {cell:[] for cell in (1,2)}
    for trace in traces:
        raw[trace.cell].extend(trace.eligible(cap,domains))
    high = {i:max(x.upper for x in pieces) for i,pieces in raw.items()}
    shifted = [sorted({t-j*(trace.model.window//4) for t in trace.model.times for j in (1,2,3)}) for trace in traces]
    parts = []
    for cell,pieces in raw.items():
        for p in pieces:
            minimum = target-high[3-cell]
            if p.upper<minimum:
                continue
            trace = traces[p.trace]
            knots = shifted[p.trace]
            edges = [p.start,*knots[bisect_right(knots,p.start):bisect_left(knots,p.stop)],p.stop]
            for a,b in pairwise(edges):
                q = p if (a,b)==(p.start,p.stop) else trace.piece(a,b)
                if q.upper>=minimum:
                    parts.append(bounds(trace,q,literal))
    return parts


def opposite_order(parts,target):
    """Audit the common-current overlap from its descending high endpoint."""
    live = {1:{},2:{}}
    expirations = []
    indexed = sorted(enumerate(parts),key=lambda row:-row[1].base.max_amp)
    for i,p in indexed:
        now = p.base.max_amp
        while expirations and -expirations[0][0]>now:
            _,idx,cell = heappop(expirations)
            del live[cell][idx]
        for q in live[3-p.base.cell].values():
            if p.base.upper+q.base.upper>=target:
                yield (p,q) if p.base.cell==1 else (q,p)
        live[p.base.cell][i] = p
        heappush(expirations,(-p.base.min_amp,i,p.base.cell))


def subtract(a,b):
    return a[0]-b[1],a[1]-b[0]


def metric_floor(a,b,target):
    if (max(a.base.min_amp,b.base.min_amp)>min(a.base.max_amp,b.base.max_amp)
            or a.base.upper+b.base.upper<target
            or max(a.half[0],b.half[0])>min(a.half[1],b.half[1])):
        return None
    differences = [subtract(x,y) for x,y in zip(a.quarters,b.quarters,strict=True)]
    lower = []
    for (lo,hi),(neg_lo,neg_hi) in (differences[:2],differences[2:]):
        lo,hi = max(lo,-neg_hi),min(hi,-neg_lo)
        if lo>hi:
            return None
        lower.append(max(Q(0),lo,-hi))
    return max(lower)


def general_quarters(trace, a, b, literal):
    span = trace.model.window//4
    model = trace.model
    cards = []
    for i in range(4):
        x,y = a+i*span,b+i*span
        edges = sorted({x,y,*model.times[bisect_right(model.times,x):bisect_left(model.times,y)],
                        *(t-span for t in model.times[bisect_right(model.times,x+span):bisect_left(model.times,y+span)])})
        ranges = [span_range(model,u,v,span,literal) for u,v in pairwise(edges if len(edges)>1 else edges*2)]
        cards.append((min(l for l,_ in ranges),max(h for _,h in ranges)))
    return cards


def witness_bound(plan, pair, traces, target, literal):
    need(sum(p.base.lower for p in pair)>=target,"continuous witness covers the terminal power floor")
    match = continuity(pair,traces,plan["half_inverse_bisections"],literal)
    if match is None:
        return None
    models = [traces[p.base.trace].model for p in pair]
    endpoints = [tuple(value(m,t,m.window,literal) for t in (p.base.start,p.base.stop))
                 for p,m in zip(pair,models,strict=True)]
    if match["mode"]=="endpoint_equality":
        lo = hi = Q(match["shared_current_A"])
        signs = [(0,0),(0,0)]
    else:
        lo,hi = map(Q,match["shared_current_bracket_A"])
        signs = [tuple(map(Q,d)) for d in match["endpoint_half_differences_A"]]
    bisect = plan["half_inverse_bisections"]

    def at(current):
        return [inverse(m,p.base,current,*edge,bisect,literal)
                for m,p,edge in zip(models,pair,endpoints,strict=True)]

    for _ in range(plan["common_mean_bisections"]):
        if lo==hi:
            break
        c = (lo+hi)/2
        boxes = [half_range(m,*ab,literal) for m,ab in zip(models,at(c),strict=True)]
        d = subtract(*boxes)
        if d[0]<=0<=d[1]:
            break
        if (d[0]>0)==(signs[0][0]>0):
            lo,signs[0] = c,d
        else:
            hi,signs[1] = c,d
    supports = [(min(a[0],b[0]),max(a[1],b[1])) for a,b in zip(at(lo),at(hi),strict=True)]
    four = [general_quarters(traces[p.base.trace],*support,literal)
            for p,support in zip(pair,supports,strict=True)]
    diffs = [subtract(a,b) for a,b in zip(*four,strict=True)]
    upper = max(max(abs(l),abs(u)) for l,u in diffs)
    return {"upper_A":upper,"shared_current_A":[lo,hi],"root_half_diff_sign_intervals_A":signs,
            "start_supports_ms":supports,"quarter_difference_intervals_A":diffs,"continuity":match}


def evaluate_case(plan,traces,cap,target,anchor,literal):
    domains = literal_starts if literal else allowed_starts
    parent_pair = []
    for row in anchor["windows"]:
        trace = traces[row["trace"]]
        a,b = map(Q,row["start_piece_ms"])
        need(any(x<=a<=b<=y for x,y in domains(trace.points,cap,trace.model.window)),"same inherited voltage support")
        base = trace.piece(a,b)
        parent_pair.append(Half(base,*half_range(trace.model,a,b,literal)))
    winner = witness_bound(plan,parent_pair,traces,target,literal)
    need(winner is not None,"existing exact half-window coincidence remains admissible")
    upper = winner["upper_A"]
    parts = preparation(traces,cap,target,domains,literal)
    raw_pairs = pairs = 0
    queue,shortlist = [],[]

    def key(a,b):
        return tuple(v for p in (a.base,b.base) for v in (p.trace,p.start,p.stop))

    for a,b in (opposite_order if literal else eligible_pairs)(parts,target):
        raw_pairs += 1
        lo = metric_floor(a,b,target)
        if lo is None:
            continue
        pairs += 1
        if lo<upper:
            label = key(a,b)
            heappush(queue,(lo,label,a,b))
            if a.base.lower+b.base.lower>=target:
                shortlist.append((lo,label,a,b))
                shortlist.sort()
                del shortlist[plan["new_continuity_candidates"]:]
    for _,_,a,b in shortlist:
        candidate = witness_bound(plan,[Half(p.base,*p.half) for p in (a,b)],traces,target,literal)
        if candidate is not None and candidate["upper_A"]<upper:
            winner,upper = candidate,candidate["upper_A"]
    steps = 0
    tolerance = Q(plan["target_enclosure_width_A"])
    while queue and upper-queue[0][0]>tolerance and steps<plan["refinement_limit"]:
        lo,label,a,b = heappop(queue)
        if a.base.stop-a.base.start>=b.base.stop-b.base.start:
            changed,other,swap = a,b,False
        else:
            changed,other,swap = b,a,True
        x,y = changed.base.start,changed.base.stop
        if x==y:
            heappush(queue,(lo,label,a,b))
            break
        trace = traces[changed.base.trace]
        mid = Q(x+y,2)
        for l,h in ((x,mid),(mid,y)):
            part = bounds(trace,trace.piece(l,h),literal)
            u,v = (other,part) if swap else (part,other)
            lower = metric_floor(u,v,target)
            if lower is not None and lower<upper:
                heappush(queue,(lower,key(u,v),u,v))
        steps += 1
    need(pairs>0,"same exact half-match feasibility")
    lower = min(upper,queue[0][0]) if queue else upper
    return {"minimum_worst_quarter_difference_A":[lower,upper],"witness":winner,
            "voltage_and_power_relevant_start_pieces":len(parts),"pair_current_and_power_candidates":raw_pairs,
            "pair_half_and_quarter_interval_candidates":pairs,"refinements":steps}


def build(plan,inputs,halves,frontier,marker,literal=False):
    _,rq,entries,_,source = inputs
    traces = []
    samples = 0
    for i,entry in enumerate(entries):
        if literal:
            raw = source_phase(entry,rq["selection"])
            points = [(t,v,amp) for _,t,v,amp in raw]
            old = next(x for x in source["recharges"] if x["file"]==entry["name"])
            need([raw[0][0],raw[-1][0]]==old["csv_rows_inclusive"] and len(points)==old["samples"],"complete literal trace extent")
        else:
            points,_,_ = phase(entry,rq)
        model = (LiteralMeans if literal else MeanMarks)(points,rq["window_ms"],rq["maximum_observed_gap_ms"])
        traces.append(Trace(i,entry["cell"],points,model))
        samples += len(points)
    total = Q(frontier["pack_terminal_requirement_W"])
    prior = {(r["cap_ticks"],r["count"]):r["windows"]["witness"] for r in frontier["cases"]}
    prior[(41000,80)] = halves["cases"]["41000"]["witness"]
    need(rq["window_ms"]==10000 and samples==203746 and prior.keys()=={tuple(row) for row in plan["cases"]},"same trace, time and half-window frontier")
    result = []
    for cap,count in plan["cases"]:
        power = ceil(MICRO*total/count)
        result.append({"cap_ticks":cap,"count":count,"required_pair_W":total/count,
                       **evaluate_case(plan,traces,cap,power,prior[cap,count],literal)})
    return marker | {"charge_window_ms":10000,"quarter_ms":2500,"source_samples":samples,
                     "pack_terminal_requirement_W":total,"cases":result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh quarter-window study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned quarter-window method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned quarter-window result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same exact quarter-window bounds")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,"source_samples":result["source_samples"],
                                      "cases_checked":len(result["cases"]),"pairs_checked":sum(r["pair_current_and_power_candidates"] for r in result["cases"]),
                                      "refinements":sum(r["refinements"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
