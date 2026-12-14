"""Find the first exact four-quarter charge match across the count band."""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction as Q
from functools import partial
from heapq import heappop, heappush
from math import ceil, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-quarter-exact-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-quarter-exact-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_exact as prior
from algebra import affine, sign, solve
from run_exact import (
    MICRO, Coverage, LiteralMeans, MeanMarks, Trace, allowed_starts, bounds, claim,
    digest, emit, literal_starts, metric_floor, need, phase, preparation, read,
    source_phase, window_key,
)


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["predecessor_receipt_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"]==receipt["independent_audit"]["status"]=="PASS","verified exact predecessor")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same exact exclusion study")
    files = ("protocol.json","README.md","run_frontier.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,read(before),freeze


def trace_inputs(inputs, literal):
    _,rq,entries,_,source = inputs
    traces = []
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
    return traces


def intersecting_pairs(parts, scale, minimum, literal):
    """Sweep one outward current range and screen the other three."""
    sweep = 3 if literal else 0
    others = [j for j in range(4) if j!=sweep]
    packed = []
    for part in parts:
        ranges = [(floor(scale*a),ceil(scale*b)) for a,b in part.quarters]
        lo,hi = ranges[sweep]
        low,high = (-hi,-lo) if literal else (lo,hi)
        packed.append((low,high,part,tuple(ranges[j] for j in others)))
    active = {1:{},2:{}}
    ends = []
    for i,(low,high,part,ranges) in enumerate(sorted(packed,key=lambda row:row[0])):
        side = part.base.cell
        while ends and ends[0][0]<low:
            _,idx,cell = heappop(ends)
            del active[cell][idx]
        (a,b),(c,d),(e,f) = ranges
        for other,(g,h),(j,k),(m,n) in active[3-side].values():
            if a<=h and g<=b and c<=k and j<=d and e<=n and m<=f and part.base.upper+other.base.upper>=minimum:
                yield (part,other) if side==1 else (other,part)
        active[side][i] = (part,*ranges)
        heappush(ends,(high,i,side))


class VoltageDomains:
    def __init__(self, trace, cap, literal):
        self.trace = trace
        domains = literal_starts if literal else allowed_starts
        intervals = list(domains(trace.points,cap,trace.model.window))
        self.starts = [a for a,_ in intervals]
        self.ends = [b for _,b in intervals]

    def clip(self, piece):
        low = bisect_left(self.ends,piece.start)
        high = bisect_right(self.starts,piece.stop)
        for start,end in zip(self.starts[low:high],self.ends[low:high],strict=True):
            yield max(start,piece.start),min(end,piece.stop)

    def contains(self, piece, normalized):
        point,b,d = affine(piece.start,piece.stop-piece.start,normalized)
        return any(sign((point-lo,b,d))>=0 and sign((hi-point,-b,d))>=0 for lo,hi in self.clip(piece))


def required_count(power, total, maximum):
    if sign((maximum*power[0]-total,maximum*power[1],power[2]))<0:
        return None
    a,b = 1,maximum
    while a<b:
        mid = (a+b)//2
        if sign((mid*power[0]-total,mid*power[1],power[2]))>=0:
            b = mid
        else:
            a = mid+1
    return a


def fallback(a, b, domains, coverage, counts):
    for x,y in domains[a.base.trace].clip(a.base):
        left = bounds(domains[a.base.trace].trace,domains[a.base.trace].trace.piece(x,y),coverage.literal)
        for x,y in domains[b.base.trace].clip(b.base):
            right = bounds(domains[b.base.trace].trace,domains[b.base.trace].trace.piece(x,y),coverage.literal)
            found,unresolved,_,steps = coverage.cover(left,right,counts)
            yield found,unresolved,steps


def build(plan, inputs, before, marker, literal=False):
    traces = trace_inputs(inputs,literal)
    samples = sum(len(trace.points) for trace in traces)
    need(samples==before["source_samples"],"same sample domain")
    total = Q(before["pack_terminal_requirement_W"])
    maximum = plan["largest_string_count"]
    minimum = ceil(MICRO*total/maximum)
    known = {}
    for case in before["cases"]:
        need(all(c["status"]=="excluded" and not c["unresolved_pairs"] for c in case["counts"]),"closed predecessor exclusions")
        known[case["cap_ticks"]] = max(c["count"] for c in case["counts"])
    domains = {cap:[VoltageDomains(trace,cap,literal) for trace in traces] for cap in known}
    cover = Coverage(traces,total,range(min(known.values())+1,maximum+1),literal,plan["low_rank_subdivisions_per_clipped_pair"])
    parts = preparation(traces,max(known),minimum,literal_starts if literal else allowed_starts,literal)
    classifications = Counter()
    first_unresolved = {}
    best = {}
    subdivisions = 0
    for a,b in intersecting_pairs(parts,plan["outer_current_units_per_A"],minimum,literal):
        if metric_floor(a,b,minimum)!=0:
            continue
        pair = (a.base,b.base)
        key = tuple(window_key(p) for p in pair)
        curves = tuple(cover.curves(*row) for row in key)
        rank,roots = solve(*curves,reverse=literal)
        classifications[rank] += 1
        if rank=="low_rank":
            for cap in known:
                counts = range(known[cap]+1,maximum+1)
                for found,unresolved,steps in fallback(a,b,domains[cap],cover,counts):
                    subdivisions += steps
                    if unresolved:
                        first_unresolved[cap] = min(first_unresolved.get(cap,maximum),min(unresolved))
                    if found:
                        count = min(found)
                        record,witness = found[count]
                        order = (count,*record)
                        if cap not in best or order<best[cap][0]:
                            best[cap] = (order,witness)
            continue
        for coords in roots:
            power,witness = cover.match(pair,curves,coords)
            count = required_count(power,total,maximum)
            if count is None:
                continue
            order = (count,key,coords)
            for cap,region in domains.items():
                if all(region[p.trace].contains(p,t) for p,t in zip(pair,coords,strict=True)):
                    need(count>known[cap],"consistent with the prior exclusion")
                    if cap not in best or order<best[cap][0]:
                        best[cap] = (order,witness | {"combined_terminal_power_W":power[:2]})
    result = []
    for cap,previous in known.items():
        count = best[cap][0][0] if cap in best else None
        unresolved = first_unresolved.get(cap)
        first_possible = min(x for x in (count,unresolved,maximum+1) if x is not None)
        result.append({"cap_ticks":cap,"previously_excluded_through":previous,"last_excluded_from_below":first_possible-1,
                       "first_unresolved_count":unresolved,"first_witness_count":count,
                       "exact_minimum_count":count if count==first_possible else None,
                       "witness":best[cap][1] if cap in best else None})
    return marker | {"charge_window_ms":before["charge_window_ms"],"quarter_ms":before["quarter_ms"],
                     "source_samples":samples,"pack_terminal_requirement_W":total,"largest_count":maximum,
                     "common_voltage_power_relevant_pieces":len(parts),"linear_systems":dict(classifications),
                     "subdivisions":subdivisions,"cases":result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh count frontier study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned count frontier method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned count frontier result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same exact four-quarter frontier")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"caps_checked":len(result["cases"]),
                                      "exact_systems_checked":sum(result["linear_systems"].values())}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
