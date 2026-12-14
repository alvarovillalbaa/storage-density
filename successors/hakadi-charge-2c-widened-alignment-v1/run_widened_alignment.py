"""Screen shared recharge charge with uncertain recorded cycle prefixes."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import pairwise, product
from math import ceil, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-aligned-complete-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-2c-aligned-complete-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_aligned_complete as prior
from run_aligned_complete import (
    ChargeCoordinate, I_SCALE, allowed_starts, bounds, claim, difference_floor, digest, downward_traces, emit,
    literal_starts, local_trace, need, read,
)
from run_half_window import value
from run_start_jitter import RollingVoltage, controls, literal_max_voltage


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["complete_nominal_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS","verified complete nominal study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected,"confined verified input")
    _,inputs,origin,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method,"same complete nominal screen")
    nominal = read(before)
    need(all(r["all_finite_counts_excluded"] for r in nominal["cases"]),"nominal exclusions retained")
    names = ("protocol.json","README.md","run_widened_alignment.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in names}}
    return plan,inputs,origin,freeze


def range_overlap(a,b):
    lo,hi = max(a[0],b[0]),min(a[1],b[1])
    return (lo,hi) if lo <= hi else None


def key(piece):
    return piece.trace,piece.start,piece.stop


def cover(traces,coordinates,cap,tolerance,scale,literal):
    domain = literal_starts if literal else allowed_starts
    eligible = [list(t.eligible(cap-1,domain)) for t in traces]
    need(all(eligible),"both known recharge domains are nonempty")
    intervals = []
    for coordinate,group in zip(coordinates,eligible,strict=True):
        rows = [(*coordinate.admissible(p.start,p.stop),floor(scale*p.min_amp),ceil(scale*p.max_amp),p)
                for p in group]
        intervals.append(sorted(rows,key=lambda r:(r[0],r[1],r[4].start)))
    left,right = intervals
    lows,highs = [x[0] for x in right],[x[1] for x in right]
    need(highs == sorted(highs),"uncertain charge interval endpoints advance monotonically")
    knots = [sorted({t-j*(trace.model.window//4) for t in trace.model.times for j in (1,2,3)}) for trace in traces]
    tolerance_ticks = floor(tolerance*scale)

    @lru_cache(maxsize=16384)
    def pieces(p):
        i = p.trace
        trace,native = traces[i],knots[i]
        a,b = p.start,p.stop
        edges = [a,*native[bisect_right(native,a):bisect_left(native,b)],b]
        return [(coordinates[i].admissible(lo,hi),bounds(trace,trace.piece(lo,hi),literal))
                for lo,hi in pairwise(edges)]

    overlaps = whole = 0
    candidates = []
    for lo,hi,low_amp,high_amp,p in left:
        first,last = bisect_left(highs,lo),bisect_right(lows,hi)
        overlaps += last-first
        for _,_,other_low,other_high,q in right[first:last]:
            if max(low_amp-other_high,other_low-high_amp) > tolerance_ticks:
                continue
            if max(p.min_amp-q.max_amp,q.min_amp-p.max_amp) > tolerance:
                continue
            whole += 1
            for (qa,a),(qb,b) in product(pieces(p),pieces(q)):
                if range_overlap(qa,qb) is not None and difference_floor(a,b) <= tolerance:
                    candidates.append((a,b))
    return {"voltage_eligible_pieces":list(map(len,eligible)),"uncertain_charge_overlap_boxes":overlaps,
            "whole_current_surviving_boxes":whole,"initial_quarter_surviving_boxes":len(candidates)},candidates


def solve(plan,traces,coordinates,cap,target,tolerance,candidates,literal):
    queue = []
    best = None
    subdivisions = 0

    @lru_cache(maxsize=16384)
    def upper(i,a,b):
        power = traces[i].model.power
        return max(controls(power,a,b,literal))

    @lru_cache(maxsize=16384)
    def sample(i,t):
        model = traces[i].model
        span = model.window//4
        return model.power.mark(t)[0],tuple(value(model,t+j*span,span,literal) for j in range(4))

    def enqueue(a,b):
        first,second = key(a.base),key(b.base)
        qa,qb = [coordinates[i].admissible(lo,hi) for i,lo,hi in (first,second)]
        if range_overlap(qa,qb) is None or difference_floor(a,b) > tolerance:
            return
        bound = upper(*first)+upper(*second)
        if best is None or bound > best[0]:
            heappush(queue,(-bound,first,second,a,b))

    def witness(first,second):
        times = [sorted({a,Q(a+b,2),b}) for _,a,b in (first,second)]
        for x,y in product(*times):
            overlap = range_overlap(coordinates[0].admissible(x,x),coordinates[1].admissible(y,y))
            if overlap is None:
                continue
            px,ix = sample(0,x)
            py,iy = sample(1,y)
            gap = max(abs(a-b) for a,b in zip(ix,iy,strict=True))
            power = px+py
            if gap <= tolerance and (best is None or power > best[0]):
                yield power,x,y,gap,overlap

    for a,b in candidates:
        enqueue(a,b)
    while queue and subdivisions < plan["maximum_subdivisions"]:
        if best is not None and ceil(target/best[0]) == ceil(target/max(best[0],-queue[0][0])):
            break
        _,first,second,a,b = heappop(queue)
        for found in witness(first,second):
            best = found
        boxes = first,second
        axis = max(range(2),key=lambda j:boxes[j][2]-boxes[j][1])
        i,left,right = boxes[axis]
        if left == right:
            need(best is not None and best[0] >= upper(*first)+upper(*second),"surviving point attains its exact bound")
            continue
        mid = Q(left+right,2)
        for lo,hi in ((left,mid),(mid,right)):
            new = bounds(traces[i],traces[i].piece(lo,hi),literal)
            enqueue(new,b) if axis == 0 else enqueue(a,new)
        subdivisions += 1
    hi = -queue[0][0] if queue else None
    result = {"subdivisions":subdivisions,"remaining_boxes":len(queue),
              "infeasibility_proved_at_all_counts":best is None and not queue,
              "minimum_closed":False,"minimum_count_lower_bound":ceil(target/hi) if hi else None,
              "minimum_count_upper_bound":None}
    if best is None:
        return result
    power,x,y,gap,overlap = best
    hi = max(power,hi) if hi else power
    lo_count,hi_count = ceil(target/hi),ceil(target/power)
    windows = []
    for i,t in enumerate((x,y)):
        trace = traces[i]
        peak = RollingVoltage(trace,literal).peak(t)+1
        need(peak <= cap,"attaining window under the worst voltage corner")
        if literal:
            need(peak == literal_max_voltage(trace.points,t,t+trace.model.window)+1,"literal peak agrees")
        p,quarters = sample(i,t)
        windows.append({"cell":i+1,"start_ms":t,"attainable_charge_Ah":coordinates[i].admissible(t,t),
                        "lower_mean_power_W":p,"quarter_means_A":quarters,"worst_peak_voltage_ticks":peak})
    return result|{"minimum_closed":lo_count == hi_count,"minimum_count_lower_bound":lo_count,
                   "minimum_count_upper_bound":hi_count,"aligned_pair_power_enclosure_W":[power,hi],
                   "witness_pack_power_lower_W":hi_count*power,"witness_start_charge_intersection_Ah":overlap,
                   "witness_nominal_quarter_gap_A":gap,"witness":windows}


def build(plan,inputs,origin,marker,literal=False):
    bias_v,bias_i = Q(origin["voltage_bias_bound_V"]),Q(origin["current_bias_bound_A"])
    tick = Q(origin["voltage_tick_V"])
    tolerance = Q(origin["tolerance_A"])-2*bias_i
    target = Q(origin["base_pack_terminal_requirement_W"])+Q(origin["reserve_W"])
    need(2*bias_v == tick and tolerance > 0,"same static window allowances")
    archive = downward_traces(inputs,bias_v/tick,bias_i*I_SCALE,literal)
    _,_,entries,_,_ = inputs
    by_name = {r["name"]:t for r,t in zip(entries,archive,strict=True)}
    traces = [local_trace(by_name[r["source_name"]],i) for i,r in enumerate(origin["traces"])]
    need([t.cell for t in traces] == [1,2] and sum(len(t.points) for t in traces) == origin["post_2c_samples"],
         "same measured post-2C phases")
    prefixes = [r["prefix"]["discharge"] for r in origin["traces"]]
    coordinates = [ChargeCoordinate(t,p,bias_i,literal) for t,p in zip(traces,prefixes,strict=True)]
    caps = plan["caps_ticks_descending"]
    need(caps == sorted(set(caps),reverse=True),"visit caps from broad to narrow")
    cases = []
    for cap in caps:
        if cases and cases[-1]["infeasibility_proved_at_all_counts"]:
            row = {"cap_ticks":cap,"infeasibility_proved_at_all_counts":True,
                   "inherited_exclusion_cap_ticks":cases[-1]["cap_ticks"]}
        else:
            summary,candidates = cover(traces,coordinates,cap,tolerance,plan["current_prefilter_units_per_A"],literal)
            row = {"cap_ticks":cap}|summary|solve(plan,traces,coordinates,cap,target,tolerance,candidates,literal)
        cases.append(row)
        print(f"Checked {cap} ticks: excluded all counts {row['infeasibility_proved_at_all_counts']}, "
              f"count bracket {row.get('minimum_count_lower_bound')}, {row.get('minimum_count_upper_bound')}",
              file=sys.stderr,flush=True)
    fields = ("charge_window_ms","quarter_ms","voltage_tick_V","current_bias_bound_A","voltage_bias_bound_V","tolerance_A",
              "base_pack_terminal_requirement_W","reserve_W","preceding_discharge_label_C","post_2c_samples",
              "transition_current_sensitivity_bound_A")
    return marker|{k:origin[k] for k in fields}|{"discharge_prefixes_Ah":[p["transition_sensitivity_enclosure_Ah"] for p in prefixes],
                    "cases":cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not OUT.exists(),"fresh wider-origin study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned wider-origin method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256,"pinned wider-origin result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result) == study.read_bytes(),"same wider-origin bounds")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "caps_checked":len(result["cases"]),"post_2c_samples":result["post_2c_samples"],
                                      "all_counts_excluded_cases":sum(r["infeasibility_proved_at_all_counts"]
                                                                      for r in result["cases"]),
                                      "closed_minimum_cases":sum(r.get("minimum_closed",False) for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
