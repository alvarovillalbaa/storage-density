"""Find the minimum per-cell charge cap at fixed quarter-current tolerance."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import product
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-quarter-tolerance-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-quarter-tolerance-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_tolerance as prior
from run_tolerance import (
    MICRO, allowed_starts, bounds, claim, difference_floor, digest, emit, literal_starts,
    need, preparation, read, trace_inputs, value, widened_pairs, window_key,
)
from audit_charge_ceiling import literal_max_voltage


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["quarter_tolerance_verification_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified fixed-cap tolerance study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,quarters,sizing,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same fixed-cap tolerance result")
    files = ("protocol.json","README.md","run_voltage_tolerance.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,quarters,sizing,read(before),freeze


class RollingVoltage:
    def __init__(self, trace, literal):
        self.times = trace.model.times
        self.volts = [p[1] for p in trace.points]
        self.window = trace.model.window
        self.literal = literal

    def at(self, t):
        i = bisect_right(self.times,t)-1
        a = self.times[i]
        v = self.volts[i]
        if t==a:
            return Q(v)
        b = self.times[i+1]
        w = self.volts[i+1]
        if self.literal:
            return Q((b-t)*v+(t-a)*w,b-a)
        return v+Q(w-v,b-a)*(t-a)

    def interior_peak(self, a, b):
        lo = bisect_left(self.times,a)
        hi = bisect_right(self.times,b)
        return max(self.volts[lo:hi],default=0)

    def peak(self, start):
        end = start+self.window
        return max(self.at(start),self.at(end),self.interior_peak(start,end))

    def lower(self, a, b):
        x,y = a+self.window,b+self.window
        return max(min(self.at(a),self.at(b)),min(self.at(x),self.at(y)),self.interior_peak(b,x))


def seed_starts(quarter_case):
    witness = quarter_case["witness"]
    return tuple((w["trace"],sum(map(Q,support))/2)
                 for w,support in zip(witness["continuity"]["windows"],witness["start_supports_ms"],strict=True))


def evaluate(plan, traces, target, floor_tick, seed, literal):
    tolerance = Q(plan["tolerance_A"])
    minimum = ceil(MICRO*target)
    voltage = [RollingVoltage(trace,literal) for trace in traces]
    queue = []
    refinements = 0

    @lru_cache(maxsize=8192)
    def power_upper(index, a, b):
        model = traces[index].model.power
        return model.bound(a,b,model.mark(a),model.mark(b))

    @lru_cache(maxsize=8192)
    def sample(index, start):
        model = traces[index].model
        span = model.window//4
        power = model.power.mark(start)[0]
        mean = tuple(value(model,start+j*span,span,literal) for j in range(4))
        return power,mean,voltage[index].peak(start)

    def candidate(pair):
        powers,means,peaks = zip(*(sample(i,t) for i,t in pair),strict=True)
        gap = max(abs(x-y) for x,y in zip(*means,strict=True))
        if sum(powers)>=target and gap<=tolerance:
            return ceil(max(peaks)),gap,pair
        return None

    best = candidate(seed)
    need(best is not None and best[0]>=floor_tick,"admissible rational seed above prior excluded caps")
    seed_tick = best[0]
    parts = preparation(traces,seed_tick,minimum,literal_starts if literal else allowed_starts,literal)

    @lru_cache(maxsize=8192)
    def voltage_lower(index, a, b):
        return voltage[index].lower(a,b)

    def enqueue(a, b):
        if difference_floor(a,b)>tolerance or a.base.upper+b.base.upper<minimum:
            return
        first,second = window_key(a.base),window_key(b.base)
        tick = max(floor_tick,ceil(max(voltage_lower(*first),voltage_lower(*second))))
        if tick<best[0] and power_upper(*first)+power_upper(*second)>=target:
            heappush(queue,(tick,first,second,a,b))

    for a,b in widened_pairs(parts,tolerance,plan["outer_current_units_per_A"],minimum,literal):
        enqueue(a,b)
    initial = len(queue)
    while queue and queue[0][0]<best[0] and refinements<plan["maximum_subdivisions_per_case"]:
        optimistic,_,_,a,b = heappop(queue)
        boxes = (a.base,b.base)
        starts = [sorted({p.start,Q(p.start+p.stop,2),p.stop}) for p in boxes]
        for x,y in product(*starts):
            entry = candidate(((a.base.trace,x),(b.base.trace,y)))
            if entry is not None and entry<best:
                need(entry[0]>=floor_tick,"earlier fixed-voltage exclusions hold")
                best = entry
        widths = [p.stop-p.start for p in boxes]
        if optimistic<best[0] and max(widths)>0:
            axis = 0 if widths[0]>=widths[1] else 1
            p = boxes[axis]
            trace = traces[p.trace]
            mid = Q(p.start+p.stop,2)
            for x,y in ((p.start,mid),(mid,p.stop)):
                child = bounds(trace,trace.piece(x,y),literal)
                enqueue(child,b) if axis==0 else enqueue(a,child)
            refinements += 1
    tick,gap,pair = best
    lower = min(tick,queue[0][0]) if queue else tick
    witness = []
    for i,start in pair:
        power,mean,peak = sample(i,start)
        if literal:
            need(peak==literal_max_voltage(traces[i].points,start,start+traces[i].model.window),
                 "independent exact peak over attaining window")
        witness.append({"trace_index":i,"start_ms":start,"mean_terminal_power_W":power,"quarter_means_A":mean,
                        "peak_voltage_ticks":peak})
    return {"last_excluded_cap_ticks":lower-1,"first_attained_cap_ticks":tick,"seed_cap_ticks":seed_tick,
            "grid_minimum_closed":tick==lower,"start_pieces":len(parts),"initial_competitive_pairs":initial,
            "subdivisions":refinements,"remaining_competitive_boxes":sum(row[0]<tick for row in queue),
            "witness_worst_quarter_difference_A":gap,"witness":witness}


def build(plan, inputs, quarters, sizing, previous, marker, literal=False):
    total = Q(previous["pack_terminal_requirement_W"])
    need(Q(sizing["minimum_dispatch_charge_AC_W"])*Q(9,10)==Q(quarters["pack_terminal_requirement_W"])==total,
         "same TalTech charge floor")
    need(Q(plan["tolerance_A"])==Q(previous["tolerance_A"]) and Q(plan["voltage_tick_V"])==Q(sizing["voltage_tick_V"]),
         "same tolerance and voltage grid")
    traces = trace_inputs(inputs,literal)
    samples = sum(len(t.points) for t in traces)
    need(samples==previous["source_samples"],"same archive sample count")
    result = []
    for rule in plan["cases"]:
        n = rule["count"]
        quarter_case = next(row for row in quarters["cases"] if row["cap_ticks"]==rule["quarter_witness_cap_ticks"])
        need(quarter_case["count"]==n,"inherited upper witness is for the same string count")
        seed = seed_starts(quarter_case)
        need([traces[i].cell for i,_ in seed]==[1,2],"one window per cell")
        power_only = sizing["voltage_brackets"][str(n)]
        need(Q(power_only["required_terminal_W_per_string"])==total/n,"same pair power threshold")
        exclusions = [r["cap_ticks"] for r in previous["cases"] if r["power_only_lower_count"]==n
                      and r["lower_count_trial"] is not None and r["lower_count_trial"]["status"]=="excluded"]
        floor = max([power_only["last_excluded_voltage_ticks"],*exclusions])+1
        row = evaluate(plan,traces,total/n,floor,seed,literal)
        need(row["seed_cap_ticks"]<=rule["quarter_witness_cap_ticks"],"seed respects inherited voltage cap")
        result.append({"count":n,"required_pair_W":total/n,"power_only_first_admitted_cap_ticks":power_only["first_admitted_voltage_ticks"],
                       "prior_last_excluded_cap_ticks":floor-1,**row})
        print(f"Checked {n} strings: {row['last_excluded_cap_ticks']}–{row['first_attained_cap_ticks']} voltage ticks",
              file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":previous["charge_window_ms"],"quarter_ms":previous["quarter_ms"],
                     "tolerance_A":Q(plan["tolerance_A"]),"voltage_tick_V":Q(plan["voltage_tick_V"]),
                     "source_samples":samples,"pack_terminal_requirement_W":total,"cases":result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh voltage tolerance frontier")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned voltage-tolerance method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned voltage-tolerance result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same voltage-tolerance brackets and witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "closed_grid_minima":sum(r["grid_minimum_closed"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
