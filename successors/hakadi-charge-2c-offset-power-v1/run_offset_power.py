"""Bound recharge power subject to a specified opening-charge allowance."""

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
PARENT = HERE.with_name("hakadi-charge-2c-origin-offset-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-origin-offset-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_origin_offset as parent
from run_origin_offset import (
    ChargeCoordinate, I_SCALE, MICRO, RollingVoltage, allowed_starts, bounds, claim,
    controls, difference_floor, digest, downward_traces, emit, literal_max_voltage,
    literal_starts, local_trace, nearest_zero, need, offset_range, preparation, read,
    value, widened_pairs, window_key,
)


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["origin_offset_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified origin-offset evidence")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected, "confined verified input")
    _, inputs, origin, parent_freeze = parent.bind()
    before = PARENT / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and read(parent.FREEZE) == parent_freeze, "same origin-offset result")
    old = read(before)
    need(plan["count"] == old["count"] and plan["caps_ticks"] == [r["cap_ticks"] for r in old["cases"]],
         "same voltage and count envelope")
    files = ("protocol.json", "README.md", "run_offset_power.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return plan, inputs, origin, old, freeze


def solve_cap(plan, traces, coordinates, cap, tolerance, literal):
    count = plan["count"]
    floor = Q(plan["pack_power_screen_floor_W"])
    minimum = ceil(MICRO * floor / count)
    goal = Q(plan["target_power_width_W"])
    domain = literal_starts if literal else allowed_starts
    parts = preparation(traces, cap-1, minimum, domain, literal)
    voltages = [RollingVoltage(trace, literal) for trace in traces]

    @lru_cache(maxsize=16384)
    def window(i, start):
        model = traces[i].model
        span = model.window // 4
        power = model.power.mean(start) if literal else model.power.mark(start)[0]
        currents = tuple(value(model, start+k*span, span, literal) for k in range(4))
        return power, currents, coordinates[i].admissible(start, start)

    @lru_cache(maxsize=16384)
    def limit(i, a, b):
        return max(controls(traces[i].model.power, a, b, literal)), coordinates[i].admissible(a,b)

    def enclosure(a,b):
        if difference_floor(a,b) > tolerance:
            return None
        first, second = window_key(a.base), window_key(b.base)
        p, q = limit(*first), limit(*second)
        upper = count * (p[0] + q[0])
        distance = abs(nearest_zero(offset_range(p[1], q[1])))
        if upper >= floor:
            return -upper, distance, first, second, a, b
        return None

    initial = []
    max_budget = Q(max(plan["opening_offset_allowance_mAh"]), 1000)
    for a,b in widened_pairs(parts, tolerance, plan["outer_current_units_per_A"], minimum, literal):
        item = enclosure(a,b)
        if item is not None and item[1] <= max_budget:
            initial.append(item)

    def candidate(x, y, budget):
        first, second = window(0,x), window(1,y)
        power = count * (first[0] + second[0])
        if power < floor or max(abs(a-b) for a,b in zip(first[1], second[1], strict=True)) > tolerance:
            return None
        d = nearest_zero(offset_range(first[2], second[2]))
        if abs(d) <= budget:
            return -power, x, y, d
        return None

    def solve(offset_mAh, seed):
        budget = Q(offset_mAh, 1000)
        best = seed
        queue = []
        for item in initial:
            if item[1] <= budget:
                heappush(queue, item)
        initial_count = len(queue)
        splits = 0
        while queue and splits < plan["maximum_subdivisions_per_case"]:
            if best is not None and best[0] - queue[0][0] <= goal:
                break
            neg, _, left, right, a, b = heappop(queue)
            starts = [{lo,Q(lo+hi,2),hi} for _,lo,hi in (left,right)]
            for x,y in product(*(sorted(s) for s in starts)):
                point = candidate(x,y,budget)
                if point is not None and (best is None or point < best):
                    best = point
            if best is not None and neg >= best[0]:
                continue
            axis = max((0,1), key=lambda i:(left,right)[i][2]-(left,right)[i][1])
            i,lo,hi = (left,right)[axis]
            need(lo < hi, "unresolved power box has positive width")
            mid = Q(lo+hi,2)
            for start,stop in ((lo,mid),(mid,hi)):
                child = bounds(traces[i], traces[i].piece(start,stop), literal)
                item = enclosure(child,b) if axis == 0 else enclosure(a,child)
                if item is not None and item[1] <= budget and (best is None or item[0] < best[0]):
                    heappush(queue,item)
            splits += 1
        remaining_upper = -queue[0][0] if queue else floor
        output = {"offset_allowance_mAh": offset_mAh, "initial_pair_boxes": initial_count,
                  "subdivisions": splits, "remaining_boxes": len(queue)}
        if best is None:
            status = "budget_limited" if queue else "no_pair_at_screen_floor"
            return output | {"status": status, "maximum_pack_power_W": [None, remaining_upper], "witness": None}, None
        neg,x,y,d = best
        lower = -neg
        upper = max(lower, remaining_upper)
        status = "enclosed" if upper-lower <= goal else "budget_limited"
        windows = []
        for i,t in enumerate((x,y)):
            power, currents, charge = window(i,t)
            peak = voltages[i].peak(t) + 1
            need(peak <= cap, "literal witness voltage cap")
            if literal:
                need(peak == literal_max_voltage(traces[i].points,t,t+traces[i].model.window)+1, "same literal rolling peak")
            windows.append({"cell": traces[i].cell, "start_ms": t, "worst_peak_voltage_ticks": peak,
                            "lower_mean_power_W": power, "nominal_quarter_means_A": currents,
                            "attainable_net_charge_Ah": charge})
        a,b = (r["attainable_net_charge_Ah"] for r in windows)
        q1 = max(a[0], b[0]-d)
        q2 = q1+d
        need(a[0] <= q1 <= a[1] and b[0] <= q2 <= b[1] and abs(d) <= budget, "attaining common adjusted charge")
        witness = {"signed_opening_offset_Ah": d, "selected_charges_Ah": [q1,q2], "windows": windows}
        return output | {"status": status, "maximum_pack_power_W": [lower,upper], "witness": witness}, best

    allowances = plan["opening_offset_allowance_mAh"]
    need(allowances == sorted(set(allowances)) and allowances[0] == 0, "nested opening-offset allowances")
    seed = None
    results = []
    for offset in allowances:
        case, seed = solve(offset, seed)
        results.append(case)
    return {"cap_ticks": cap, "start_pieces": len(parts), "cases": results}


def build(plan, inputs, origin, old, marker, literal=False):
    bias_v,bias_i = Q(origin["voltage_bias_bound_V"]),Q(origin["current_bias_bound_A"])
    tick = Q(origin["voltage_tick_V"])
    tolerance = Q(origin["tolerance_A"])-2*bias_i
    required = Q(origin["base_pack_terminal_requirement_W"])+Q(origin["reserve_W"])
    need(2*bias_v == tick and tolerance > 0 and plan["pack_power_screen_floor_W"] < required,
         "same bias and quarter allowances and a screen below the dispatch target")
    archive = downward_traces(inputs,bias_v/tick,bias_i*I_SCALE,literal)
    by_name = {r["name"]:t for r,t in zip(inputs[2],archive,strict=True)}
    traces = [local_trace(by_name[r["source_name"]],i) for i,r in enumerate(origin["traces"])]
    prefixes = [r["prefix"]["discharge"] for r in origin["traces"]]
    need([t.cell for t in traces] == [1,2] and sum(len(t.points) for t in traces) == origin["post_2c_samples"]
         and all(p["stop_ms"] == t.model.times[0] for p,t in zip(prefixes,traces,strict=True))
         and all(i >= 0 for t in traces for _,_,i in t.points), "same measured post-2C phases with monotone coordinates")
    coordinates = [ChargeCoordinate(t,p,bias_i,literal) for t,p in zip(traces,prefixes,strict=True)]
    rows = []
    for cap, past in zip(plan["caps_ticks"],old["cases"],strict=True):
        row = solve_cap(plan,traces,coordinates,cap,tolerance,literal)
        m,M = map(Q,past["minimum_absolute_offset_Ah"])
        for case in row["cases"]:
            low,high = case["maximum_pack_power_W"]
            budget = Q(case["offset_allowance_mAh"],1000)
            need(not (budget < m and low is not None and low >= required)
                 and not (budget >= M and high < required), "consistent with verified power-target offset bracket")
        print(f"Checked {cap} ticks: {row['start_pieces']} pieces for {len(row['cases'])} allowances",file=sys.stderr,flush=True)
        rows.append(row)
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V",
              "tolerance_A", "base_pack_terminal_requirement_W", "reserve_W", "post_2c_samples",
              "preceding_discharge_label_C", "transition_current_sensitivity_bound_A")
    return marker | {k:origin[k] for k in fields} | {"count":plan["count"], "pack_power_screen_floor_W":plan["pack_power_screen_floor_W"],
                                                     "dispatch_pack_power_with_reserve_W":required, "cap_results":rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh offset-power study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned offset-power method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        result = build(*inputs,marker)
        emit(result)
        claim(study,result)
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned offset-power outcome")
    result = build(*inputs,marker,literal=args.action=="audit")
    need(emit(result) == study.read_bytes(), "same power brackets and witnesses")
    if args.action == "audit":
        rows = [r for cap in result["cap_results"] for r in cap["cases"]]
        sys.stdout.buffer.write(emit({"status":"PASS","study_sha256":args.study_sha256,"cases":len(rows),
                                      "enclosed":sum(r["status"]=="enclosed" for r in rows),
                                      "no_pair_at_screen_floor":sum(r["status"]=="no_pair_at_screen_floor" for r in rows),
                                      "budget_limited":sum(r["status"]=="budget_limited" for r in rows),
                                      "post_2c_samples":result["post_2c_samples"]}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
