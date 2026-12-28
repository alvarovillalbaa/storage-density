"""Bound the opening-charge correction for the post-2C recharge archive."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import product
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.with_name("hakadi-charge-2c-widened-alignment-v1")
RECEIPT = HERE.parents[1] / "docs/results/2026/12-03/hakadi-charge-2c-widened-alignment-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PREVIOUS))
import run_widened_alignment as prior
from run_aligned_complete import (
    ChargeCoordinate, I_SCALE, allowed_starts, bounds, claim, difference_floor,
    digest, downward_traces, emit, literal_starts, local_trace, need, read,
)
from run_half_window import value
from run_start_jitter import MICRO, RollingVoltage, controls, literal_max_voltage, preparation, widened_pairs, window_key


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["widened_alignment_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified widened-origin exclusion")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected,
             "confined verified input")
    _, inputs, origin, previous_method = prior.bind()
    before = PREVIOUS / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == previous_method, "same widened-origin result")
    previous = read(before)
    need(all(row["infeasibility_proved_at_all_counts"] for row in previous["cases"])
         and plan["caps_ticks"] == sorted(row["cap_ticks"] for row in previous["cases"])
         and plan["count"] == origin["count"], "same excluded caps and inherited string count")
    files = ("protocol.json", "README.md", "run_origin_offset.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return plan, inputs, origin, freeze


def offset_range(first, second):
    return second[0] - first[1], second[1] - first[0]


def nearest_zero(interval):
    return min(max(Q(0), interval[0]), interval[1])


def solve(plan, traces, coordinates, cap, target, tolerance, literal):
    minimum = ceil(MICRO * target)
    domain = literal_starts if literal else allowed_starts
    parts = preparation(traces, cap - 1, minimum, domain, literal)
    precision = Q(plan["target_bracket_width_Ah"])
    queue = []
    best = None
    subdivisions = 0

    @lru_cache(maxsize=16384)
    def power_upper(i, a, b):
        return max(controls(traces[i].model.power, a, b, literal))

    @lru_cache(maxsize=16384)
    def window(i, start):
        model = traces[i].model
        span = model.window // 4
        power = model.power.mean(start) if literal else model.power.mark(start)[0]
        return power, tuple(value(model, start + k * span, span, literal) for k in range(4))

    def enqueue(a, b):
        if difference_floor(a, b) > tolerance:
            return
        first, second = window_key(a.base), window_key(b.base)
        if power_upper(*first) + power_upper(*second) < target:
            return
        interval = offset_range(*(coordinates[i].admissible(lo, hi) for i, lo, hi in (first, second)))
        lower = abs(nearest_zero(interval))
        if best is None or lower < best[0]:
            heappush(queue, (lower, first, second, a, b))

    def sample(x, y):
        power1, currents1 = window(0, x)
        power2, currents2 = window(1, y)
        gap = max(abs(a - b) for a, b in zip(currents1, currents2, strict=True))
        if gap > tolerance or power1 + power2 < target:
            return None
        charges = [p.admissible(t, t) for p, t in zip(coordinates, (x, y), strict=True)]
        offset = nearest_zero(offset_range(*charges))
        return abs(offset), x, y, offset

    for a, b in widened_pairs(parts, tolerance, plan["outer_current_units_per_A"], minimum, literal):
        enqueue(a, b)
    initial = len(queue)
    while queue and subdivisions < plan["maximum_subdivisions_per_case"]:
        if best is not None and best[0] - queue[0][0] <= precision:
            break
        lower, first, second, a, b = heappop(queue)
        times = [sorted({lo, Q(lo + hi, 2), hi}) for _, lo, hi in (first, second)]
        for x, y in product(*times):
            point = sample(x, y)
            if point is not None and (best is None or point < best):
                best = point
        if best is not None and lower >= best[0]:
            continue
        axis = max((0, 1), key=lambda i: (first, second)[i][2] - (first, second)[i][1])
        i, left, right = (first, second)[axis]
        need(left < right, "a surviving point is attained")
        mid = Q(left + right, 2)
        for lo, hi in ((left, mid), (mid, right)):
            child = bounds(traces[i], traces[i].piece(lo, hi), literal)
            enqueue(child, b) if axis == 0 else enqueue(a, child)
        subdivisions += 1

    result = {"cap_ticks": cap, "initial_pair_boxes": initial, "subdivisions": subdivisions,
              "remaining_boxes": len(queue), "precision_met": False,
              "minimum_absolute_offset_Ah": [queue[0][0] if queue else None, None]}
    if best is None:
        return result
    upper, x, y, offset = best
    lower = min(upper, queue[0][0]) if queue else upper
    windows = []
    for i, start in enumerate((x, y)):
        trace = traces[i]
        peak = RollingVoltage(trace, literal).peak(start) + 1
        need(peak <= cap, "witness satisfies the worst voltage corner")
        if literal:
            need(peak == literal_max_voltage(trace.points, start, start + trace.model.window) + 1,
                 "literal peak agrees")
        power, currents = window(i, start)
        windows.append({"cell": trace.cell, "start_ms": start, "worst_peak_voltage_ticks": peak,
                        "lower_mean_power_W": power, "nominal_quarter_means_A": currents,
                        "attainable_net_charge_Ah": coordinates[i].admissible(start, start)})
    first, second = (row["attainable_net_charge_Ah"] for row in windows)
    charge1 = max(first[0], second[0] - offset)
    charge2 = charge1 + offset
    need(charge1 <= first[1] and second[0] <= charge2 <= second[1],
         "witness opening shift aligns attainable charges")
    return result | {"precision_met": upper - lower <= precision,
                     "minimum_absolute_offset_Ah": [lower, upper],
                     "witness_cell_1_minus_cell_2_opening_Ah": offset,
                     "witness_selected_net_charge_Ah": [charge1, charge2],
                     "witness": windows}


def build(plan, inputs, origin, marker, literal=False):
    bias_v, bias_i = Q(origin["voltage_bias_bound_V"]), Q(origin["current_bias_bound_A"])
    tick = Q(origin["voltage_tick_V"])
    tolerance = Q(origin["tolerance_A"]) - 2 * bias_i
    count = plan["count"]
    target = (Q(origin["base_pack_terminal_requirement_W"]) + Q(origin["reserve_W"])) / count
    need(2 * bias_v == tick and tolerance > 0, "same static window allowances")
    archive = downward_traces(inputs, bias_v / tick, bias_i * I_SCALE, literal)
    _, _, entries, _, _ = inputs
    by_name = {r["name"]: t for r, t in zip(entries, archive, strict=True)}
    traces = [local_trace(by_name[r["source_name"]], i) for i, r in enumerate(origin["traces"])]
    need([t.cell for t in traces] == [1, 2] and sum(len(t.points) for t in traces) == origin["post_2c_samples"],
         "same measured post-2C phases")
    need(all(i >= 0 for t in traces for _, _, i in t.points), "charge endpoints are monotone in start time")
    prefixes = [r["prefix"]["discharge"] for r in origin["traces"]]
    need([p["stop_ms"] for p in prefixes] == [t.model.times[0] for t in traces], "continuous recharge origin")
    coordinates = [ChargeCoordinate(t, p, bias_i, literal) for t, p in zip(traces, prefixes, strict=True)]
    cases = []
    for cap in plan["caps_ticks"]:
        row = solve(plan, traces, coordinates, cap, target, tolerance, literal)
        cases.append(row)
        print(f"Checked {cap} ticks: {row['initial_pair_boxes']} initial pairs, "
              f"{row['subdivisions']} splits, precision met {row['precision_met']}", file=sys.stderr, flush=True)
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V",
              "tolerance_A", "base_pack_terminal_requirement_W", "reserve_W", "preceding_discharge_label_C",
              "post_2c_samples", "transition_current_sensitivity_bound_A")
    return marker | {k: origin[k] for k in fields} | {"count": count, "required_pair_W": target, "cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh opening-offset study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned opening-offset method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned opening-offset result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same opening-offset bounds and witnesses")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "caps_checked": len(result["cases"]),
                                      "precision_met_cases": sum(row["precision_met"] for row in result["cases"]),
                                      "post_2c_samples": result["post_2c_samples"]}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
