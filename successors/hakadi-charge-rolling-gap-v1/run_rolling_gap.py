"""Bound the minimum peak moving-average current gap in the feasible archive."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush, merge
from itertools import pairwise, product
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-instantaneous-gap-v1")
RECEIPT = OWNER/"docs/results/2026/12-03/hakadi-charge-instantaneous-gap-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PREVIOUS))
import run_instantaneous_gap as prior
from run_instantaneous_gap import CurrentSignal, I_SCALE, claim, digest, downward_traces, emit, interval_distance, need, read
from run_voltage_tolerance import (
    MICRO, RollingVoltage, allowed_starts, bounds, difference_floor, literal_max_voltage,
    literal_starts, preparation, value, widened_pairs, window_key,
)
from run_quarters import span_range


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["instantaneous_gap_verification_sha256"]
    need(pin==digest(RECEIPT) and receipt["exact_replay"] and receipt["status"]==receipt["independent_audit"]["status"]=="PASS",
         "verified instantaneous gap")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve()==src and src.is_relative_to(ROOT) and digest(src)==expected,"confined verified input")
    _,inputs,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before)==receipt["study_sha256"] and digest(prior.FREEZE)==receipt["freeze_sha256"]
         and read(prior.FREEZE)==method,"same instantaneous gap result")
    files = ("protocol.json","README.md","run_rolling_gap.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in files}}
    return plan,inputs,read(before),freeze


def relative_knots(signal, start, span, final):
    a = [t-start for t in signal.inner_knots(start,start+final)]
    b = [t-start-span for t in signal.inner_knots(start+span,start+span+final)]
    return a,b


def peak_mean_gap(first, second, i1, i2, x, y, window, span, literal):
    final = window-span
    tails = (*relative_knots(i1,x,span,final),*relative_knots(i2,y,span,final))
    if literal:
        edges = list(dict.fromkeys(merge((0,final),*tails)))
    else:
        edges = sorted({0,final,*(t for row in tails for t in row)})

    def mean(t):
        return value(first,x+t,span,literal)-value(second,y+t,span,literal)

    def derivative(t):
        return Q(i1.at(x+t+span)-i1.at(x+t)-i2.at(y+t+span)+i2.at(y+t),I_SCALE*span)

    current = mean(0)
    best = (abs(current),0)
    previous_slope = derivative(0)
    for left,right in pairwise(edges):
        slope = derivative(right)
        if previous_slope*slope<0:
            gap = Q(left-right)*previous_slope/(slope-previous_slope)
            at = left+gap
            turning = mean(at) if literal else current+gap*previous_slope/2
            best = max(best,(abs(turning),-at))
        current = mean(right) if literal else current+(right-left)*(previous_slope+slope)/2
        best = max(best,(abs(current),-right))
        previous_slope = slope
    peak,at = best
    need(abs(mean(-at))==peak,"integrated moving peak agrees with direct exact charge")
    return peak,-at


def mean_interval(model, signal, a, b, span, literal):
    knots = [a,*signal.inner_knots(a,b),*(t-span for t in signal.inner_knots(a+span,b+span)),b]
    edges = sorted(set(knots))
    ranges = [span_range(model,x,y,span,literal) for x,y in pairwise(edges if len(edges)>1 else edges*2)]
    return min(x for x,_ in ranges),max(y for _,y in ranges)


def evaluate(plan,traces,span,cap,target,tolerance,seed,literal):
    signals = [CurrentSignal(t,literal) for t in traces]
    voltage = [RollingVoltage(t,literal) for t in traces]
    window = traces[0].model.window
    spacing = plan["relative_probe_step_ms"]
    probes = sorted({*range(0,window-span,spacing),window-span})
    width = Q(plan["target_bracket_width_A"])
    minimum = ceil(MICRO*target)
    queue = []
    refinements = 0

    @lru_cache(maxsize=8192)
    def power_upper(index,a,b):
        model = traces[index].model.power
        return model.bound(a,b,model.mark(a),model.mark(b))

    @lru_cache(maxsize=8192)
    def sample(index,t):
        model = traces[index].model
        quarter = window//4
        means = tuple(value(model,t+j*quarter,quarter,literal) for j in range(4))
        return model.power.mark(t)[0],means

    @lru_cache(maxsize=16384)
    def mean_range(index,a,b):
        return mean_interval(traces[index].model,signals[index],a,b,span,literal)

    @lru_cache(maxsize=4096)
    def peak(i,x,j,y):
        return peak_mean_gap(traces[i].model,traces[j].model,signals[i],signals[j],x,y,window,span,literal)

    def candidate(pair):
        powers,means = zip(*(sample(i,t) for i,t in pair),strict=True)
        if sum(powers)<target or max(abs(a-b) for a,b in zip(*means,strict=True))>tolerance:
            return None
        (i,x),(j,y) = pair
        amplitude,at = peak(i,x,j,y)
        return amplitude,pair,at

    best = candidate(seed)
    need(best is not None and all(voltage[i].peak(t)<=cap for i,t in seed),"inherited witness is feasible")
    seed_peak = best[0]
    domains = literal_starts if literal else allowed_starts
    parts = preparation(traces,cap,minimum,domains,literal)

    def enqueue(a,b):
        quarter_floor = difference_floor(a,b)
        if quarter_floor>tolerance or a.base.upper+b.base.upper<minimum:
            return
        first,second = window_key(a.base),window_key(b.base)
        if power_upper(*first)+power_upper(*second)<target:
            return
        i,x0,x1 = first
        j,y0,y1 = second
        lower = quarter_floor if span==window//4 else Q(0)
        for t in probes:
            lower = max(lower,interval_distance(mean_range(i,x0+t,x1+t),mean_range(j,y0+t,y1+t)))
            if lower>=best[0]:
                return
        x,y = Q(x0+x1,2),Q(y0+y1,2)
        _,at = peak(i,x,j,y)
        lower = max(lower,interval_distance(mean_range(i,x0+at,x1+at),mean_range(j,y0+at,y1+at)))
        if lower<best[0]:
            heappush(queue,(lower,first,second,a,b))

    for a,b in widened_pairs(parts,tolerance,plan["outer_current_units_per_A"],minimum,literal):
        enqueue(a,b)
    initial = len(queue)
    while queue and best[0]-queue[0][0]>width and refinements<plan["maximum_subdivisions_per_case"]:
        optimistic,_,_,a,b = heappop(queue)
        boxes = (a.base,b.base)
        starts = [sorted({p.start,Q(p.start+p.stop,2),p.stop}) for p in boxes]
        for x,y in product(*starts):
            entry = candidate(((a.base.trace,x),(b.base.trace,y)))
            if entry is not None and entry<best:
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
    upper,pair,at = best
    lower = min(upper,queue[0][0]) if queue else upper
    witness = []
    for i,start in pair:
        power,means = sample(i,start)
        v_peak = voltage[i].peak(start)
        need(v_peak<=cap,"attaining window respects the translated voltage cap")
        if literal:
            tr = traces[i]
            need(v_peak==literal_max_voltage(tr.points,start,start+window),"separate voltage peak over attaining window")
        witness.append({"trace_index":i,"start_ms":start,"worst_case_mean_power_W":power,
                        "negative_offset_quarter_means_A":means,"negative_offset_peak_voltage_ticks":v_peak})
    return {"start_pieces":len(parts),"initial_competitive_pairs":initial,"subdivisions":refinements,
            "remaining_competitive_boxes":sum(row[0]<upper for row in queue),
            "seed_nominal_peak_gap_A":seed_peak,"minimum_nominal_peak_gap_enclosure_A":[lower,upper],
            "target_width_met":upper-lower<=width,"witness_peak_relative_ms":at,"witness":witness}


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
    need([r["count"] for r in previous["cases"]]==plan["case_counts"],"same cap cases as instantaneous study")
    results = []
    for old in previous["cases"]:
        cap,n = old["cap_ticks"],old["count"]
        target = (total+reserve)/n
        need(target==Q(old["required_pair_W"]),"same pair power floor")
        seed = tuple((w["trace_index"],Q(w["start_ms"])) for w in old["witness"])
        need([traces[i].cell for i,_ in seed]==[1,2],"one window per recorded cell")
        for span in plan["rolling_spans_ms"]:
            stats = evaluate(plan,traces,span,cap-1,target,tolerance-allowance,seed,literal)
            lower,upper = [p+allowance for p in stats["minimum_nominal_peak_gap_enclosure_A"]]
            results.append({"count":n,"cap_ticks":cap,"rolling_span_ms":span,"required_pair_W":target,
                            "minimum_worst_case_rolling_gap_enclosure_A":[lower,upper],**stats})
            print(f"Checked {n} strings at {cap} ticks, {span} ms: {float(1000*lower):.6f}–{float(1000*upper):.6f} mA",
                  file=sys.stderr,flush=True)
    return marker | {"charge_window_ms":previous["charge_window_ms"],"quarter_ms":previous["quarter_ms"],
                     "voltage_tick_V":tick,"source_samples":samples,"tolerance_A":tolerance,
                     "voltage_bias_bound_V":voltage_bias,"current_bias_bound_A":current_bias,
                     "base_pack_terminal_requirement_W":total,"reserve_W":reserve,"cases":results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action=="seal":
        need(not OUT.exists(),"fresh moving gap study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned moving gap method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first)==marker and digest(study)==args.study_sha256,"pinned moving gap result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result)==study.read_bytes(),"same moving gap bounds and witnesses")
    if args.action=="audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "source_samples":result["source_samples"],"cases_checked":len(result["cases"]),
                                      "target_width_cases":sum(r["target_width_met"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__=="__main__":
    main()
