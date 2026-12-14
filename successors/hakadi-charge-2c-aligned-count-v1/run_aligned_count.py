"""Certify a fixed-start count at equal post-2C terminal charge."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-cycle-origin-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-cycle-origin-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0,str(PREVIOUS))
import run_cycle_origin as prior
from run_cycle_origin import I_SCALE, MS_PER_HOUR, claim, digest, emit, need, read
from run_charge_history import local_trace
from run_channel_lag import downward_traces
from run_quarters import bounds
from run_start_jitter import (
    MICRO, RollingVoltage, allowed_starts, controls, difference_floor, literal_max_voltage, literal_starts,
    preparation, window_key, worst_gap,
)


def bind():
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["cycle_origin_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS","verified earlier-origin study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)):pin}
    for path,expected in sources.items():
        src = ROOT/path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected,"confined verified input")
    _,inputs,_,method = prior.bind()
    before = PREVIOUS/"results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method,"same recorded cycle origins")
    names = ("protocol.json","README.md","run_aligned_count.py")
    freeze = {"study":plan["study"],"source_sha256":sources,"files_sha256":{name:digest(HERE/name) for name in names}}
    return plan,inputs,read(before),freeze


class ChargeCoordinate:
    def __init__(self, trace, origin, bias, literal):
        self.trace = trace
        self.nominal_prefix = Q(origin["nominal_signed_Ah"])
        self.uncertain_prefix = tuple(map(Q,origin["transition_sensitivity_enclosure_Ah"]))
        self.recharge_start = trace.model.times[0]
        self.bias = bias
        self.literal = literal

    @lru_cache(maxsize=16384)
    def at(self,t):
        model = self.trace.model
        twice = model.charge2(t) if self.literal else model.current_at(t)[0]
        return Q(twice,2*I_SCALE*MS_PER_HOUR)

    def nominal(self,t):
        return self.nominal_prefix+self.at(t)+self.bias*(t-self.recharge_start)/MS_PER_HOUR

    def admissible(self,a,b):
        lo,hi = self.uncertain_prefix
        return lo+self.at(a),hi+self.at(b)+2*self.bias*(b-self.recharge_start)/MS_PER_HOUR

    def inverse(self,a,b,q,refinements):
        low,high = self.nominal(a),self.nominal(b)
        need(low <= q <= high,"common charge inside piece range")
        if q == low:
            return a,a
        if q == high:
            return b,b
        for _ in range(refinements):
            mid = Q(a+b,2)
            actual = self.nominal(mid)
            if actual == q:
                return mid,mid
            if actual < q:
                a = mid
            else:
                b = mid
        return a,b


def paired(parts, coordinates, minimum, widened):
    groups = [[p for p in parts if p.base.trace == i] for i in range(2)]
    peak = [max(p.base.upper for p in group) for group in groups]
    intervals = []
    for i,group in enumerate(groups):
        coordinate = coordinates[i]
        records = []
        for p in group:
            if p.base.upper+peak[1-i] < minimum:
                continue
            a,b = p.base.start,p.base.stop
            lo,hi = coordinate.admissible(a,b) if widened else (coordinate.nominal(a),coordinate.nominal(b))
            records.append((lo,hi,p))
        intervals.append(sorted(records,key=lambda item:(item[0],item[1],window_key(item[2].base))))
    left,right = intervals
    lows,highs = [x[0] for x in right],[x[1] for x in right]
    need(highs == sorted(highs),"paired charge intervals advance in archive order")
    for lo,hi,p in left:
        for _,_,q in right[bisect_left(highs,lo):bisect_right(lows,hi)]:
            if p.base.upper+q.base.upper >= minimum:
                yield p,q


def project(plan, traces, coordinates, cap, floor, tolerance, literal):
    ceiling = plan["count_ceiling"]
    target = floor/ceiling
    minimum = ceil(MICRO*target)
    domains = literal_starts if literal else allowed_starts
    parts = preparation(traces,cap-1,minimum,domains,literal)
    queue = []
    subdivisions = 0
    best = None

    @lru_cache(maxsize=16384)
    def power_bounds(i,a,b):
        c = controls(traces[i].model.power,a,b,literal)
        return min(c),max(c)

    def charge_range(key):
        i,a,b = key
        return coordinates[i].nominal(a),coordinates[i].nominal(b)

    def enqueue(a,b):
        if difference_floor(a,b) > tolerance:
            return
        first,second = window_key(a.base),window_key(b.base)
        x,y = charge_range(first),charge_range(second)
        if max(x[0],y[0]) > min(x[1],y[1]):
            return
        upper = power_bounds(*first)[1]+power_bounds(*second)[1]
        if upper >= target and (best is None or upper > best[0]):
            heappush(queue,(-upper,first,second,a,b))

    def witness(first,second):
        x,y = charge_range(first),charge_range(second)
        q = Q(max(x[0],y[0])+min(x[1],y[1]),2)
        windows = []
        for i,a,b in (first,second):
            lo,hi = coordinates[i].inverse(a,b,q,plan["inverse_bisections"])
            p = bounds(traces[i],traces[i].piece(lo,hi),literal)
            windows.append({"cell":i+1,"trace_index":i,"start_bracket_ms":[lo,hi],
                            "nominal_charge_bracket_Ah":charge_range((i,lo,hi)),
                            "quarter_mean_enclosures_A":p.quarters,"mean_power_enclosure_W":power_bounds(i,lo,hi)})
        gap = max(worst_gap(a,b) for a,b in zip(*(w["quarter_mean_enclosures_A"] for w in windows),strict=True))
        power = sum(w["mean_power_enclosure_W"][0] for w in windows)
        return (power,q,gap,windows) if gap <= tolerance and power >= target else None

    for a,b in paired(parts,coordinates,minimum,False):
        enqueue(a,b)
    initial = len(queue)
    while queue and subdivisions < plan["maximum_subdivisions"]:
        if best is not None and ceil(floor/best[0]) == ceil(floor/max(best[0],-queue[0][0])):
            break
        _,first,second,a,b = heappop(queue)
        hit = witness(first,second)
        if hit is not None and (best is None or hit[0] > best[0]):
            best = hit
        widths = [first[2]-first[1],second[2]-second[1]]
        axis = max(range(2),key=lambda j:widths[j])
        i,left,right = (first,second)[axis]
        if left == right:
            need(hit is not None,"a surviving point has an exact witness")
            continue
        mid = Q(left+right,2)
        for lo,hi in ((left,mid),(mid,right)):
            child = bounds(traces[i],traces[i].piece(lo,hi),literal)
            enqueue(child,b) if axis == 0 else enqueue(a,child)
        subdivisions += 1
    upper = -queue[0][0] if queue else None
    result = {"initial_nominal_pair_boxes":initial,"subdivisions":subdivisions,"remaining_boxes":len(queue),
              "cap_ticks":cap,"minimum_count_lower_bound":ceiling+1 if upper is None else ceil(floor/upper),
              "minimum_count_upper_bound":None,"minimum_closed":False,"aligned_pair_power_enclosure_W":None}
    if best is None:
        return result
    power,q,gap,windows = best
    upper = max(power,upper) if upper is not None else power
    lo,hi = ceil(floor/upper),ceil(floor/power)
    for row,trace in zip(windows,traces,strict=True):
        a,b = row["start_bracket_ms"]
        end = b+trace.model.window
        voltage = RollingVoltage(trace,literal)
        peak = max(voltage.at(a),voltage.at(end),voltage.interior_peak(a,end))+1
        need(peak <= cap,"whole inverse bracket respects worst voltage")
        if literal:
            need(peak == literal_max_voltage(trace.points,a,end)+1,"literal peak bounds the inverse window")
        row["worst_peak_voltage_ticks"] = peak
    result |= {"minimum_count_lower_bound":lo,"minimum_count_upper_bound":hi,"minimum_closed":lo == hi,
               "aligned_pair_power_enclosure_W":[power,upper],"witness_common_charge_Ah":q,
               "witness_nominal_quarter_gap_upper_A":gap,"witness_pack_power_lower_W":hi*power,"witness":windows}
    if lo == hi:
        cutoff = floor/(lo-1)
        units = ceil(MICRO*cutoff)
        survivors = sum(difference_floor(a,b) <= tolerance and power_bounds(*window_key(a.base))[1]
                        +power_bounds(*window_key(b.base))[1] >= cutoff
                        for a,b in paired(parts,coordinates,units,True))
        result["widened_origin_screen_below_minimum"] = {"count":lo-1,"surviving_outer_boxes":survivors,
                                                        "excluded":survivors == 0}
    return result


def build(plan,inputs,before,marker,literal=False):
    bias_v,bias_i = Q(before["voltage_bias_bound_V"]),Q(before["current_bias_bound_A"])
    tick = Q(before["voltage_tick_V"])
    tolerance = Q(before["tolerance_A"])-2*bias_i
    floor = Q(before["base_pack_terminal_requirement_W"])+Q(before["reserve_W"])
    need(2*bias_v == tick and tolerance > 0,"same static sensor cases")
    archive = downward_traces(inputs,bias_v/tick,bias_i*I_SCALE,literal)
    _,_,entries,_,_ = inputs
    by_name = {r["name"]:t for r,t in zip(entries,archive,strict=True)}
    traces = [local_trace(by_name[r["source_name"]],i) for i,r in enumerate(before["traces"])]
    need([t.cell for t in traces] == [1,2] and sum(len(t.points) for t in traces) == before["post_2c_samples"],
         "same measured post-2C phases")
    prefixes = [r["prefix"]["discharge"] for r in before["traces"]]
    need([p["stop_ms"] for p in prefixes] == [t.model.times[0] for t in traces],"continuous recharge origin")
    coordinates = [ChargeCoordinate(t,p,bias_i,literal) for t,p in zip(traces,prefixes,strict=True)]
    cases = []
    for cap in plan["caps_ticks"]:
        result = project(plan,traces,coordinates,cap,floor,tolerance,literal)
        cases.append(result)
        print(f"Checked {cap} ticks: count bounds {result['minimum_count_lower_bound']}, "
              f"{result['minimum_count_upper_bound']}",file=sys.stderr,flush=True)
    fields = ("charge_window_ms","quarter_ms","voltage_tick_V","current_bias_bound_A","voltage_bias_bound_V",
              "tolerance_A","base_pack_terminal_requirement_W","reserve_W","preceding_discharge_label_C","post_2c_samples")
    return marker|{k:before[k] for k in fields}|{"count_ceiling":plan["count_ceiling"],
                    "discharge_origin_prefixes":prefixes,"cases":cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs,method = bind()
    if args.action == "seal":
        need(not OUT.exists(),"fresh aligned-count study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,"pinned aligned-count method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256,"pinned aligned-count result")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result) == study.read_bytes(),"same aligned count and inverse witnesses")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,
                                      "caps_checked":len(result["cases"]),"post_2c_samples":result["post_2c_samples"],
                                      "closed_nominal_minima":sum(c["minimum_closed"] for c in result["cases"]),
                                      "widened_exclusions":sum(c.get("widened_origin_screen_below_minimum",{}).get("excluded",False)
                                                               for c in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
