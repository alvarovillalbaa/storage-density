"""Enclose the largest independent current offset at fixed cap and reserve."""

import argparse
from bisect import bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import pairwise, product
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-bias-reserve-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-bias-reserve-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_bias_reserve as prior
from run_bias_reserve import I_SCALE, claim, digest, downward_traces, emit, need, read
from run_voltage_tolerance import (
    MICRO, RollingVoltage, allowed_starts, bounds, difference_floor, literal_max_voltage,
    literal_starts, preparation, value, widened_pairs, window_key,
)


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["bias_reserve_verification_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified fixed-bias reserve")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,_,_,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same fixed-bias result")
    files = ("protocol.json","README.md","run_bias_limit.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,read(before),freeze


class MeanVoltage(RollingVoltage):
    def __init__(self, trace, tick, literal):
        super().__init__(trace,literal)
        self.tick = tick
        self.prefix = [Q(0)]
        for (t,u),(v,w) in zip(pairwise(self.times),pairwise(self.volts),strict=True):
            self.prefix.append(self.prefix[-1]+(u-t)*(v+w))

    def integral2(self, t):
        j = bisect_right(self.times,t)-1
        return self.prefix[j]+(t-self.times[j])*(self.volts[j]+self.at(t))

    def average(self, t):
        return (self.integral2(t+self.window)-self.integral2(t))*self.tick/(2*self.window)

    def minimum_average(self, a, b):
        low = min(self.average(a),self.average(b))
        da = self.at(a+self.window)-self.at(a)
        db = self.at(b+self.window)-self.at(b)
        if da<0<db:
            low = min(low,self.average(a-(b-a)*da/(db-da)))
        return low

    def direct_average(self, t):
        end = t+self.window
        a = bisect_right(self.times,t)
        b = bisect_right(self.times,end)
        times = [t,*self.times[a:b],end]
        volts = [self.at(t),*self.volts[a:b],self.at(end)]
        area = sum((y-x)*(u+v) for (x,y),(u,v) in zip(pairwise(times),pairwise(volts),strict=True))
        return area*self.tick/(2*self.window)


def radius_limit(power, voltage, difference, required_power, tolerance):
    return min((power-required_power)/voltage,(tolerance-difference)/2)


def evaluate(plan, traces, voltage, cap, target, tolerance, seed, literal):
    width = Q(plan["target_bracket_width_A"])
    minimum = ceil(MICRO*target)
    domains = literal_starts if literal else allowed_starts
    queue = []
    refinements = 0

    @lru_cache(maxsize=8192)
    def power_upper(index, a, b):
        model = traces[index].model.power
        return model.bound(a,b,model.mark(a),model.mark(b))

    @lru_cache(maxsize=8192)
    def lower_mean_voltage(index, a, b):
        return voltage[index].minimum_average(a,b)

    @lru_cache(maxsize=8192)
    def sample(index, start):
        model = traces[index].model
        span = model.window//4
        return model.power.mark(start)[0],voltage[index].average(start),tuple(
            value(model,start+j*span,span,literal) for j in range(4))

    def candidate(pair):
        powers,volts,means = zip(*(sample(i,t) for i,t in pair),strict=True)
        gap = max(abs(a-b) for a,b in zip(*means,strict=True))
        radius = radius_limit(sum(powers),sum(volts),gap,target,tolerance)
        return -radius,pair

    best = candidate(seed)
    need(best[0]<=0 and all(voltage[i].peak(t)<=cap for i,t in seed),"inherited witness is feasible")
    seed_radius = -best[0]
    parts = preparation(traces,cap,minimum,domains,literal)

    def enqueue(a, b):
        gap = difference_floor(a,b)
        if (tolerance-gap)/2<=-best[0] or a.base.upper+b.base.upper<minimum:
            return
        first,second = window_key(a.base),window_key(b.base)
        p = power_upper(*first)+power_upper(*second)
        if p<target:
            return
        v = lower_mean_voltage(*first)+lower_mean_voltage(*second)
        optimistic = -radius_limit(p,v,gap,target,tolerance)
        if optimistic<best[0]:
            heappush(queue,(optimistic,first,second,a,b))

    for a,b in widened_pairs(parts,tolerance-2*seed_radius,plan["outer_current_units_per_A"],minimum,literal):
        enqueue(a,b)
    initial = len(queue)
    while queue and best[0]-queue[0][0]>width and refinements<plan["maximum_subdivisions_per_case"]:
        optimistic,_,_,a,b = heappop(queue)
        boxes = (a.base,b.base)
        starts = [sorted({p.start,Q(p.start+p.stop,2),p.stop}) for p in boxes]
        for x,y in product(*starts):
            entry = candidate(((a.base.trace,x),(b.base.trace,y)))
            if entry<best:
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
    neg_radius,pair = best
    lower = -neg_radius
    upper = max(lower,-queue[0][0]) if queue else lower
    witness = []
    for i,start in pair:
        power,mean_v,means = sample(i,start)
        peak = voltage[i].peak(start)
        need(peak<=cap,"attaining window respects the translated voltage cap")
        if literal:
            tr = traces[i]
            need(peak==literal_max_voltage(tr.points,start,start+tr.model.window)
                 and mean_v==voltage[i].direct_average(start),"separate voltage integration and peak check")
        witness.append({"trace_index":i,"start_ms":start,"zero_current_offset_power_W":power,
                        "negative_voltage_offset_mean_V":mean_v,"nominal_quarter_means_A":means,
                        "negative_voltage_offset_peak_ticks":peak})
    gap = max(abs(a-b) for a,b in zip(*(w["nominal_quarter_means_A"] for w in witness),strict=True))+2*lower
    power = sum(w["zero_current_offset_power_W"]-lower*w["negative_voltage_offset_mean_V"] for w in witness)
    need(gap<=tolerance and power>=target,"exact worst-case requirements at the attainable bias radius")
    return {"start_pieces":len(parts),"initial_competitive_pairs":initial,"subdivisions":refinements,
            "remaining_competitive_boxes":sum(row[0]<neg_radius for row in queue),
            "seed_radius_A":seed_radius,"max_bias_radius_enclosure_A":[lower,upper],
            "target_width_met":upper-lower<=width,"attained_worst_case_quarter_difference_A":gap,
            "attained_worst_case_pair_power_W":power,"witness":witness}


def build(plan, inputs, previous, marker, literal=False):
    total = Q(previous["base_pack_terminal_requirement_W"])
    reserve = Q(previous["reserve_W"])
    tolerance = Q(previous["tolerance_A"])
    tick = Q(previous["voltage_tick_V"])
    voltage_bias = Q(previous["voltage_bias_bound_V"])
    v_drop = voltage_bias/tick
    need(2*v_drop==1,"one-tick translation at the positive voltage offset")
    traces = downward_traces(inputs,v_drop,0,literal)
    samples = sum(len(t.points) for t in traces)
    need(samples==previous["source_samples"],"same archive sample count")
    need(all(i>tolerance*I_SCALE/2 for t in traces for _,_,i in t.points),"positive signals throughout the widest current bias")
    voltage = [MeanVoltage(t,tick,literal) for t in traces]
    results = []
    for rule in plan["cases"]:
        cap,n = rule["cap_ticks"],rule["count"]
        row = next(r for r in previous["cases"] if r["count"]==n and r["current_bias_mode"]==rule["seed_mode"])
        need(row["status"]=="attained" and row["first_attained_robust_cap_ticks"]<=cap,"prior witness respects the selected cap")
        seed = tuple((w["trace_index"],Q(w["start_ms"])) for w in row["negative_offset_proof"]["witness"])
        need([traces[i].cell for i,_ in seed]==[1,2],"one window per recorded cell")
        stats = evaluate(plan,traces,voltage,cap-1,(total+reserve)/n,tolerance,seed,literal)
        results.append({"count":n,"cap_ticks":cap,"required_pair_W":(total+reserve)/n,**stats})
        lo,hi = stats["max_bias_radius_enclosure_A"]
        print(f"Checked {n} strings at {cap} ticks: {float(10**6*lo):.6f}–{float(10**6*hi):.6f} microamps",
              file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":previous["charge_window_ms"],"quarter_ms":previous["quarter_ms"],
                     "voltage_tick_V":tick,"source_samples":samples,"tolerance_A":tolerance,
                     "voltage_bias_bound_V":voltage_bias,"base_pack_terminal_requirement_W":total,
                     "reserve_W":reserve,"cases":results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh bias limit study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned bias limit method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned bias limit result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same limit enclosures and attaining witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "target_width_cases":sum(r["target_width_met"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
