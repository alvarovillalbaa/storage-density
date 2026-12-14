"""Verify the first moving-average compatibility duration on a discrete grid."""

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
PREVIOUS = HERE.with_name("hakadi-charge-rolling-gap-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-rolling-gap-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_rolling_gap as prior
from run_rolling_gap import (
    CurrentSignal, I_SCALE, MICRO, RollingVoltage, allowed_starts, bounds, claim,
    difference_floor, digest, downward_traces, emit, interval_distance, literal_max_voltage,
    literal_starts, mean_interval, need, peak_mean_gap, preparation, read, value, widened_pairs, window_key,
)


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["rolling_gap_verification_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified moving-gap results")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same moving-gap result")
    files = ("protocol.json","README.md","run_rolling_span.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,read(before),freeze


def scan(plan,traces,cap,target,tolerance,seed,inherited_exclusions,literal):
    signals = [CurrentSignal(t,literal) for t in traces]
    voltage = [RollingVoltage(t,literal) for t in traces]
    window = traces[0].model.window
    step = plan["duration_tick_ms"]
    spacing = plan["relative_probe_step_ms"]
    need(window%step==0,"duration grid includes the complete window")
    minimum = ceil(MICRO*target)

    @lru_cache(maxsize=16384)
    def power_upper(index,a,b):
        model = traces[index].model.power
        return model.bound(a,b,model.mark(a),model.mark(b))

    @lru_cache(maxsize=16384)
    def sample(index,t):
        model = traces[index].model
        quarter = window//4
        means = tuple(value(model,t+j*quarter,quarter,literal) for j in range(4))
        return model.power.mark(t)[0],means

    @lru_cache(maxsize=8192)
    def base_feasible(pair):
        powers,means = zip(*(sample(i,t) for i,t in pair),strict=True)
        return sum(powers)>=target and max(abs(a-b) for a,b in zip(*means,strict=True))<=tolerance

    def possible(a,b):
        return (a.base.upper+b.base.upper>=minimum and difference_floor(a,b)<=tolerance
                and power_upper(*window_key(a.base))+power_upper(*window_key(b.base))>=target)

    need(base_feasible(seed) and all(voltage[i].peak(t)<=cap for i,t in seed),"inherited witness is feasible")
    domains = literal_starts if literal else allowed_starts
    parts = preparation(traces,cap,minimum,domains,literal)
    pairs = sorted(((a,b) for a,b in widened_pairs(parts,tolerance,plan["outer_current_units_per_A"],minimum,literal)
                    if possible(a,b)),key=lambda pair:tuple(window_key(p.base) for p in pair))
    preferred = {}
    witness_starts = seed

    def decide(span):
        nonlocal witness_starts
        final = window-span
        probes = tuple(dict.fromkeys((0,final,Q(final,2),*range(spacing,final,spacing))))
        refinements = 0
        queue = []

        @lru_cache(maxsize=16384)
        def average(index,t):
            return value(traces[index].model,t,span,literal)

        @lru_cache(maxsize=32768)
        def mean_range(index,a,b):
            return mean_interval(traces[index].model,signals[index],a,b,span,literal)

        @lru_cache(maxsize=4096)
        def peak(i,x,j,y):
            return peak_mean_gap(traces[i].model,traces[j].model,signals[i],signals[j],x,y,window,span,literal)

        def candidate(pair):
            if not base_feasible(pair):
                return None
            (i,x),(j,y) = pair
            if any(abs(average(i,x+t)-average(j,y+t))>tolerance for t in probes):
                return None
            gap,at = peak(i,x,j,y)
            if gap<=tolerance:
                return gap,at
            return None

        def witness(pair,result):
            nonlocal witness_starts
            witness_starts = pair
            gap,at = result
            rows = []
            for i,t in pair:
                p,means = sample(i,t)
                peak_voltage = voltage[i].peak(t)
                need(peak_voltage<=cap,"attaining window respects the translated voltage cap")
                if literal:
                    need(peak_voltage==literal_max_voltage(traces[i].points,t,t+window),"separate voltage peak check")
                rows.append({"trace_index":i,"start_ms":t,"worst_case_mean_power_W":p,
                             "negative_offset_quarter_means_A":means,"negative_offset_peak_voltage_ticks":peak_voltage})
            return {"status":"attained","nominal_peak_rolling_gap_A":gap,"witness_peak_relative_ms":at,
                    "witness":rows,"subdivisions":refinements}

        def enqueue(a,b,check_midpoint):
            first,second = window_key(a.base),window_key(b.base)
            i,x0,x1 = first
            j,y0,y1 = second
            lower = Q(0)
            hint = min(preferred.get((first,second),0),final)
            for t in dict.fromkeys((hint,*probes)):
                gap = interval_distance(mean_range(i,x0+t,x1+t),mean_range(j,y0+t,y1+t))
                if gap>tolerance:
                    preferred[first,second] = t
                    return
                lower = max(lower,gap)
            if check_midpoint:
                x,y = Q(x0+x1,2),Q(y0+y1,2)
                _,t = peak(i,x,j,y)
                lower = max(lower,interval_distance(mean_range(i,x0+t,x1+t),mean_range(j,y0+t,y1+t)))
            if lower<=tolerance:
                heappush(queue,(lower,first,second,a,b))

        hit = candidate(witness_starts)
        if hit is not None:
            return witness(witness_starts,hit)|{"initial_competitive_pairs":0}
        for a,b in pairs:
            enqueue(a,b,False)
        initial = len(queue)
        while queue and refinements<plan["maximum_subdivisions_per_duration"]:
            _,_,_,a,b = heappop(queue)
            boxes = (a.base,b.base)
            starts = [sorted({p.start,Q(p.start+p.stop,2),p.stop}) for p in boxes]
            for x,y in product(*starts):
                pair = ((a.base.trace,x),(b.base.trace,y))
                hit = candidate(pair)
                if hit is not None:
                    return witness(pair,hit)|{"initial_competitive_pairs":initial}
            widths = [p.stop-p.start for p in boxes]
            if max(widths)>0:
                axis = 0 if widths[0]>=widths[1] else 1
                p = boxes[axis]
                trace = traces[p.trace]
                mid = Q(p.start+p.stop,2)
                for x,y in ((p.start,mid),(mid,p.stop)):
                    child = bounds(trace,trace.piece(x,y),literal)
                    q,r = (child,b) if axis==0 else (a,child)
                    if possible(q,r):
                        enqueue(q,r,True)
                refinements += 1
        return {"status":"unresolved" if queue else "excluded","subdivisions":refinements,
                "initial_competitive_pairs":initial,"remaining_boxes":len(queue)}

    excluded = set(inherited_exclusions)
    records = []
    for span in range(window,0,-step):
        if span in inherited_exclusions:
            row = {"status":"excluded","method":"inherited"}
        else:
            multiple = max((k for k in excluded if k>span and k%span==0),default=0)
            if multiple:
                row = {"status":"excluded","method":"partition","excluded_multiple_ms":multiple}
            else:
                row = decide(span)|{"method":"numerical"}
                if row["status"]=="excluded":
                    excluded.add(span)
        records.append({"span_ms":span,**row})
    need(records[0]["status"]=="attained","full window inherits the fixed-quarter witness")
    first = min(r["span_ms"] for r in records if r["status"]=="attained")
    unresolved = [r["span_ms"] for r in records if r["status"]=="unresolved"]
    previous_possible = min([first,*unresolved])
    return {"start_pieces":len(parts),"base_pairs":len(pairs),"first_attained_span_ms":first,
            "last_excluded_below_first_possible_ms":previous_possible-step,"first_grid_duration_closed":first==previous_possible,
            "grid":sorted(records,key=lambda r:r["span_ms"])}


def build(plan,inputs,previous,marker,literal=False):
    total = Q(previous["base_pack_terminal_requirement_W"])
    reserve = Q(previous["reserve_W"])
    tick = Q(previous["voltage_tick_V"])
    voltage_bias = Q(previous["voltage_bias_bound_V"])
    current_bias = Q(previous["current_bias_bound_A"])
    allowance = 2*current_bias
    tolerance = Q(previous["tolerance_A"])
    need(2*voltage_bias==tick and 0<allowance<tolerance,"same voltage grid and nominal tolerance")
    traces = downward_traces(inputs,voltage_bias/tick,current_bias*I_SCALE,literal)
    samples = sum(len(t.points) for t in traces)
    need(samples==previous["source_samples"],"same archive sample count")
    cases = sorted({(r["count"],r["cap_ticks"]) for r in previous["cases"]})
    results = []
    for n,cap in cases:
        rows = [r for r in previous["cases"] if r["count"]==n and r["cap_ticks"]==cap]
        exclusions = {r["rolling_span_ms"] for r in rows if Q(r["minimum_worst_case_rolling_gap_enclosure_A"][0])>tolerance}
        need(exclusions=={1000,2500},"same two shorter-span exclusions")
        seed_row = next(r for r in rows if r["rolling_span_ms"]==2500)
        seed = tuple((w["trace_index"],Q(w["start_ms"])) for w in seed_row["witness"])
        need([traces[i].cell for i,_ in seed]==[1,2],"one window per recorded cell")
        target = (total+reserve)/n
        need(target==Q(seed_row["required_pair_W"]),"same pair power floor")
        proof = scan(plan,traces,cap-1,target,tolerance-allowance,seed,exclusions,literal)
        results.append({"count":n,"cap_ticks":cap,"required_pair_W":target,**proof})
        print(f"Checked {n} strings at {cap} ticks: first attained {proof['first_attained_span_ms']} ms, closed {proof['first_grid_duration_closed']}",
              file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":previous["charge_window_ms"],"quarter_ms":previous["quarter_ms"],
                     "duration_tick_ms":plan["duration_tick_ms"],"voltage_tick_V":tick,"source_samples":samples,
                     "tolerance_A":tolerance,"voltage_bias_bound_V":voltage_bias,"current_bias_bound_A":current_bias,
                     "base_pack_terminal_requirement_W":total,"reserve_W":reserve,"cases":results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh duration-grid study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned duration-grid method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned duration-grid result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same duration grid and witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "closed_first_durations":sum(r["first_grid_duration_closed"] for r in result["cases"]),
                                      "grid_decisions":sum(len(r["grid"]) for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
