"""Minimize the admissible per-cell cap for fixed charge and power budgets."""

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
PARENT = HERE.with_name("hakadi-charge-2c-offset-power-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-offset-power-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_offset_power as parent
from run_offset_power import (
    ChargeCoordinate, I_SCALE, MICRO, RollingVoltage, allowed_starts, bounds, claim,
    controls, difference_floor, digest, downward_traces, emit, literal_max_voltage,
    literal_starts, local_trace, nearest_zero, need, offset_range, preparation, read,
    value, widened_pairs, window_key,
)


def bind():
    plan = read(HERE / "protocol.json")
    proof = read(RECEIPT)
    pin = plan["offset_power_verification_sha256"]
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"] and
         proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified offset-power evidence")
    sources = proof["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    solar_bindings = {
        "solar-capture/docs/results/2026/12-03/pv-hakadi-charge-threshold-verification.json",
        "solar-capture/successors/pv-hakadi-charge-threshold-v1/results/study.json",
    }
    for path, expected in sources.items():
        src = ROOT/path
        need(src.resolve() == src and (src.is_relative_to(OWNER) or path in solar_bindings)
             and digest(src) == expected, "confined verified inputs")
    _, inputs, origin, _, upstream_method = parent.bind()
    study = PARENT / "results/study.json"
    need(digest(study) == proof["study_sha256"] and digest(parent.FREEZE) == proof["freeze_sha256"]
         and read(parent.FREEZE) == upstream_method, "same audited seed power and windows")
    old = read(study)
    names = ("README.md", "protocol.json", "run_offset_voltage.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {n:digest(HERE/n) for n in names}}
    return plan, inputs, origin, old, freeze


def solve(plan, traces, coordinates, target, tolerance, budget, seed, literal):
    voltages = [RollingVoltage(trace, literal) for trace in traces]
    limit_tick = plan["excluded_seed_ticks"]+1
    min_micro = ceil(MICRO*target)
    queue = []

    @lru_cache(maxsize=16384)
    def window(i, start):
        model = traces[i].model
        span = model.window//4
        power = model.power.mean(start) if literal else model.power.mark(start)[0]
        means = tuple(value(model,start+j*span,span,literal) for j in range(4))
        return power, means, coordinates[i].admissible(start,start), voltages[i].peak(start)+1

    @lru_cache(maxsize=16384)
    def box_limits(i, lo, hi):
        return (max(controls(traces[i].model.power, lo, hi, literal)), coordinates[i].admissible(lo,hi),
                voltages[i].lower(lo,hi)+1)

    def candidate(x, y):
        first, second = window(0,x), window(1,y)
        if first[0]+second[0] < target or max(abs(a-b) for a,b in zip(first[1],second[1],strict=True)) > tolerance:
            return None
        delta = nearest_zero(offset_range(first[2], second[2]))
        tick = ceil(max(first[3], second[3]))
        return (tick,x,y,delta) if abs(delta) <= budget else None

    best = candidate(*seed)
    need(best is not None and limit_tick <= best[0] <= plan["attaining_seed_ticks"], "inherited attaining seed")
    seed_tick = best[0]
    parts = preparation(traces, seed_tick-1, min_micro, literal_starts if literal else allowed_starts, literal)

    def push(a,b):
        if difference_floor(a,b) > tolerance:
            return
        left, right = window_key(a.base), window_key(b.base)
        p, q = box_limits(*left), box_limits(*right)
        tick = max(limit_tick,ceil(max(p[2],q[2])))
        if tick < best[0] and p[0]+q[0] >= target and abs(nearest_zero(offset_range(p[1],q[1]))) <= budget:
            heappush(queue, (tick,left,right,a,b))

    for a,b in widened_pairs(parts,tolerance,plan["outer_current_units_per_A"],min_micro,literal):
        push(a,b)
    initial = len(queue)
    steps = 0
    while queue and queue[0][0] < best[0] and steps < plan["maximum_subdivisions_per_case"]:
        optimistic,left,right,a,b = heappop(queue)
        times = [sorted({lo,Q(lo+hi,2),hi}) for _,lo,hi in (left,right)]
        for x,y in product(*times):
            point = candidate(x,y)
            if point is not None:
                need(point[0] >= limit_tick, "earlier voltage exclusion holds")
                best = min(best,point)
        if optimistic >= best[0]:
            continue
        axis = max((0,1),key=lambda j:(left,right)[j][2]-(left,right)[j][1])
        i,lo,hi = (left,right)[axis]
        if lo < hi:
            mid = Q(lo+hi,2)
            for u,v in ((lo,mid),(mid,hi)):
                child = bounds(traces[i],traces[i].piece(u,v),literal)
                push(child,b) if axis == 0 else push(a,child)
            steps += 1
    tick,x,y,delta = best
    excluded = min(tick,queue[0][0])-1 if queue else tick-1
    windows = []
    for i,start in enumerate((x,y)):
        power, means, charges, peak = window(i,start)
        if literal:
            need(peak == literal_max_voltage(traces[i].points,start,start+traces[i].model.window)+1,
                 "literal worst-corner peak agrees")
        windows.append({"cell":traces[i].cell,"start_ms":start,"lower_mean_power_W":power,
                        "nominal_quarter_means_A":means,"attainable_net_charge_Ah":charges,
                        "worst_peak_voltage_ticks":peak})
    a,b = (r["attainable_net_charge_Ah"] for r in windows)
    q1 = max(a[0],b[0]-delta)
    q2 = q1+delta
    need(a[0] <= q1 <= a[1] and b[0] <= q2 <= b[1] and abs(delta) <= budget, "attaining charge alignment")
    return {"seed_cap_ticks":seed_tick,"last_excluded_cap_ticks":excluded,"first_attained_cap_ticks":tick,
            "grid_minimum_closed":excluded+1 == tick,"start_pieces":len(parts),"initial_competitive_pairs":initial,
            "subdivisions":steps,"remaining_competitive_boxes":sum(item[0] < tick for item in queue),
            "witness":{"signed_opening_offset_Ah":delta,"selected_charges_Ah":[q1,q2],"windows":windows}}


def build(plan, inputs, origin, old, marker, literal=False):
    bias_v,bias_i = Q(origin["voltage_bias_bound_V"]),Q(origin["current_bias_bound_A"])
    tick = Q(origin["voltage_tick_V"])
    tolerance = Q(origin["tolerance_A"])-2*bias_i
    base,reserve = Q(origin["base_pack_terminal_requirement_W"]),Q(origin["reserve_W"])
    need(2*bias_v == tick and tolerance > 0 and plan["count"] == old["count"] == origin["count"], "same static corners")
    archive = downward_traces(inputs,bias_v/tick,bias_i*I_SCALE,literal)
    by_name = {r["name"]:t for r,t in zip(inputs[2],archive,strict=True)}
    traces = [local_trace(by_name[r["source_name"]],i) for i,r in enumerate(origin["traces"])]
    prefixes = [r["prefix"]["discharge"] for r in origin["traces"]]
    need([t.cell for t in traces] == [1,2] and sum(len(t.points) for t in traces) == origin["post_2c_samples"]
         and all(p["stop_ms"] == t.model.times[0] for p,t in zip(prefixes,traces,strict=True))
         and all(i >= 0 for t in traces for _,_,i in t.points), "same post-2C phases and monotone charge coordinates")
    coordinates = [ChargeCoordinate(t,p,bias_i,literal) for t,p in zip(traces,prefixes,strict=True)]
    caps = {s["cap_ticks"]:{r["offset_allowance_mAh"]:r for r in s["cases"]} for s in old["cap_results"]}
    results = []
    for amount in plan["opening_offset_allowance_mAh"]:
        low, high = (caps[plan[k]][amount] for k in ("excluded_seed_ticks","attaining_seed_ticks"))
        need(Q(low["maximum_pack_power_W"][1]) < base and Q(high["maximum_pack_power_W"][0]) >= base+reserve,
             "upstream voltage bounds straddle the two fixed power targets")
        seed = [Q(w["start_ms"]) for w in high["witness"]["windows"]]
        for role in plan["power_roles"]:
            target = base if role == "dispatch" else base+reserve
            case = solve(plan,traces,coordinates,target/plan["count"],tolerance,Q(amount,1000),seed,literal)
            results.append({"allowance_mAh":amount,"power_role":role,"required_terminal_W":target,**case})
            print(f"Checked {amount} mAh {role}: {case['last_excluded_cap_ticks']}–{case['first_attained_cap_ticks']} ticks",
                  file=sys.stderr,flush=True)
    fields = ("charge_window_ms","quarter_ms","voltage_tick_V","current_bias_bound_A","voltage_bias_bound_V",
              "tolerance_A","base_pack_terminal_requirement_W","reserve_W","post_2c_samples",
              "preceding_discharge_label_C","transition_current_sensitivity_bound_A")
    return marker | {k:origin[k] for k in fields} | {"count":plan["count"],"cases":results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=("seal","capture","replay","audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh offset-voltage study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned offset-voltage method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first, study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned offset-voltage result")
    result = build(*inputs,marker,literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same voltage bounds and attaining windows")
    if args.action == "audit":
        cases = result["cases"]
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,"cases":len(cases),
            "closed_grid_minima":sum(r["grid_minimum_closed"] for r in cases),"post_2c_samples":result["post_2c_samples"]}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
