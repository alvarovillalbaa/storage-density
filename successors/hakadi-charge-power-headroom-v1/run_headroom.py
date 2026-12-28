"""Bound maximum archive power with fixed voltage and quarter-current limits."""

import argparse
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
PREVIOUS = HERE.with_name("hakadi-charge-voltage-tolerance-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-voltage-tolerance-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_voltage_tolerance as prior
from run_voltage_tolerance import (
    MICRO, RollingVoltage, allowed_starts, bounds, claim, difference_floor, digest, emit,
    literal_max_voltage, literal_starts, need, preparation, read, trace_inputs, value, widened_pairs, window_key,
)


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["voltage_tolerance_verification_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified voltage crossover")
    need(receipt["independent_audit"]["closed_grid_minima"]==len(plan["case_counts"]),"all inherited cap minima closed")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,_,_,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same voltage crossover results")
    files = ("protocol.json","README.md","run_headroom.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,read(before),freeze


def evaluate(plan, traces, cap, target, tolerance, width, seed, literal):
    domain = literal_starts if literal else allowed_starts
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
        return power,mean

    def candidate(pair):
        powers,means = zip(*(sample(i,t) for i,t in pair),strict=True)
        gap = max(abs(x-y) for x,y in zip(*means,strict=True))
        return -sum(powers),gap,pair

    best = candidate(seed)
    need(best[1]<=tolerance and -best[0]>=target,"inherited witness covers charge power and quarter tolerance")
    for i,t in seed:
        need(voltage[i].peak(t)<=cap,"inherited full window respects voltage cap")
    seed_power = -best[0]
    minimum = ceil(MICRO*seed_power)
    parts = preparation(traces,cap,minimum,domain,literal)

    def enqueue(a, b):
        if a.base.upper+b.base.upper<minimum or difference_floor(a,b)>tolerance:
            return
        first,second = window_key(a.base),window_key(b.base)
        optimistic = -power_upper(*first)-power_upper(*second)
        if optimistic<best[0]:
            heappush(queue,(optimistic,first,second,a,b))

    for a,b in widened_pairs(parts,tolerance,plan["outer_current_units_per_A"],minimum,literal):
        enqueue(a,b)
    initial = len(queue)
    while queue and best[0]-queue[0][0]>width and refinements<plan["maximum_subdivisions_per_case"]:
        optimistic,_,_,a,b = heappop(queue)
        boxes = (a.base,b.base)
        starts = [sorted({p.start,Q(p.start+p.stop,2),p.stop}) for p in boxes]
        for x,y in product(*starts):
            entry = candidate(((a.base.trace,x),(b.base.trace,y)))
            if entry[1]<=tolerance and entry<best:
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
    neg_power,gap,pair = best
    lower = -neg_power
    upper = max(lower,-queue[0][0]) if queue else lower
    witness = []
    for i,start in pair:
        power,mean = sample(i,start)
        peak = voltage[i].peak(start)
        need(peak<=cap,"attaining window respects the fixed voltage cap")
        if literal:
            need(peak==literal_max_voltage(traces[i].points,start,start+traces[i].model.window),
                 "independent exact peak over attaining window")
        witness.append({"trace_index":i,"start_ms":start,"mean_terminal_power_W":power,
                        "quarter_means_A":mean,"peak_voltage_ticks":peak})
    return {"start_pieces":len(parts),"initial_competitive_pairs":initial,"subdivisions":refinements,
            "remaining_competitive_boxes":sum(row[0]<neg_power for row in queue),
            "seed_pair_power_W":seed_power,"max_pair_power_enclosure_W":[lower,upper],
            "target_width_met":upper-lower<=width,"witness_worst_quarter_difference_A":gap,"witness":witness}


def build(plan, inputs, before, marker, literal=False):
    total = Q(before["pack_terminal_requirement_W"])
    tolerance = Q(before["tolerance_A"])
    pack_width = Q(plan["target_pack_bracket_width_W"])
    traces = trace_inputs(inputs,literal)
    samples = sum(len(t.points) for t in traces)
    need(samples==before["source_samples"],"same archive sample count")
    cases = []
    seen = []
    for old in before["cases"]:
        n = old["count"]
        seen.append(n)
        target = Q(old["required_pair_W"])
        need(old["grid_minimum_closed"] and target*n==total,"same certified cap and power requirement")
        seed = tuple((w["trace_index"],Q(w["start_ms"])) for w in old["witness"])
        need([traces[i].cell for i,_ in seed]==[1,2],"one window per recorded cell")
        for added in plan["added_cap_ticks"]:
            cap = old["first_attained_cap_ticks"]+added
            row = evaluate(plan,traces,cap,target,tolerance,pack_width/n,seed,literal)
            margins = [n*p-total for p in row["max_pair_power_enclosure_W"]]
            cases.append({"count":n,"cap_ticks":cap,"added_cap_ticks":added,
                          "required_pair_W":target,"max_pack_power_margin_enclosure_W":margins,**row})
            print(f"Checked {n} strings at {cap} ticks: {float(margins[0]):.6f}–{float(margins[1]):.6f} W pack margin",
                  file=sys.stderr,flush=True)
    need(seen==plan["case_counts"],"all preregistered counts covered")
    return marker | {"charge_window_ms":before["charge_window_ms"],"quarter_ms":before["quarter_ms"],
                     "tolerance_A":tolerance,"voltage_tick_V":Q(before["voltage_tick_V"]),
                     "source_samples":samples,"pack_terminal_requirement_W":total,"cases":cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh power headroom study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned power headroom method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned power headroom result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same maximum power bounds and witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "target_width_cases":sum(r["target_width_met"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
