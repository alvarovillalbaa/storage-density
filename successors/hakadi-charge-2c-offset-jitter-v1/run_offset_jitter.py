"""Bound post-2C recharge start uncertainty at fixed opening allowances."""

import argparse
from bisect import bisect_left, bisect_right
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
PARENT = HERE.with_name("hakadi-charge-2c-offset-voltage-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-offset-voltage-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_offset_voltage as parent
from run_offset_voltage import (
    ChargeCoordinate, I_SCALE, MICRO, RollingVoltage, allowed_starts, claim, controls, difference_floor,
    digest, downward_traces, emit, literal_max_voltage, literal_starts, local_trace, need, preparation,
    read, widened_pairs, window_key,
)
from run_start_jitter import CurrentSignal, interval_distance, mean_interval, worst_gap


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["offset_voltage_verification_sha256"]
    proof = read(RECEIPT)
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"] and
         proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified offset-voltage evidence")
    sources = proof["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    solar_bindings = {
        "solar-capture/docs/results/2026/12-03/pv-hakadi-charge-threshold-verification.json",
        "solar-capture/successors/pv-hakadi-charge-threshold-v1/results/study.json",
    }
    for path, want in sources.items():
        src = ROOT/path
        need(src.resolve() == src and (src.is_relative_to(OWNER) or path in solar_bindings) and digest(src) == want,
             "confined pinned sources")
    old, inputs, origin, _, frozen = parent.bind()
    previous = PARENT / "results/study.json"
    need(digest(parent.FREEZE) == proof["freeze_sha256"] and read(parent.FREEZE) == frozen
         and digest(previous) == proof["study_sha256"], "same frozen voltage study")
    need(plan["count"] == old["count"] == origin["count"] and plan["caps_ticks"] == [40600, old["attaining_seed_ticks"]]
         and plan["corners"] == [[148, "dispatch_with_reserve"], [150, "dispatch"]], "registered timing scope")
    files = ("README.md", "protocol.json", "run_offset_jitter.py")
    freeze = {"study": plan["study"], "source_sha256": sources, "files_sha256": {n: digest(HERE/n) for n in files}}
    return plan, inputs, origin, read(previous), freeze


def correction(first, second):
    return second[0]-first[1], second[1]-first[0]


def enclosed(interval, allowance):
    lo, hi = max(-allowance, interval[0]), min(allowance, interval[1])
    return (lo, hi) if lo <= hi else None


def scan(plan, traces, coordinates, cap, target, tolerance, allowance, seed, literal):
    signals = [CurrentSignal(trace, literal) for trace in traces]
    voltages = [RollingVoltage(trace, literal) for trace in traces]
    window = traces[0].model.window
    quarter = window//4
    tick = Q(plan["radius_tick_ms"])
    domain_fn = literal_starts if literal else allowed_starts
    domains = [domain_fn(trace.points, cap, window) for trace in traces]
    minimum = ceil(MICRO*target)
    parts = preparation(traces, cap, minimum, domain_fn, literal)

    @lru_cache(maxsize=16384)
    def averages(i, a, b):
        return tuple(mean_interval(traces[i].model, signals[i], a+k*quarter, b+k*quarter, quarter, literal)
                     for k in range(4))

    @lru_cache(maxsize=16384)
    def power_pieces(i, a, b):
        trace = traces[i]
        edges = (a, *trace.grid[bisect_right(trace.grid, a):bisect_left(trace.grid, b)], b)
        return tuple((left, right, controls(trace.model.power, left, right, literal)) for left, right in pairwise(edges))

    def power_upper(i, a, b):
        return max(max(c) for _, _, c in power_pieces(i, a, b))

    pairs = sorted({(window_key(p.base), window_key(q.base))
                    for p, q in widened_pairs(parts, tolerance, plan["outer_current_units_per_A"], minimum, literal)
                    if difference_floor(p, q) <= tolerance
                    and power_upper(*window_key(p.base))+power_upper(*window_key(q.base)) >= target})

    @lru_cache(maxsize=16384)
    def charge(i, t):
        return coordinates[i].admissible(t, t)

    def decide(radius_ticks, preferred):
        radius = radius_ticks*tick
        shifts = tuple(dict.fromkeys((-radius, radius, Q(0))))
        safe = [[(lo+radius, hi-radius) for lo, hi in domain if hi-lo >= 2*radius] for domain in domains]

        def candidate(pair):
            if not all(any(lo <= t <= hi for lo, hi in safe[i]) for i, t in pair):
                return None
            terms = [(charge(i, t+radius)[0], charge(i, t-radius)[1]) for i, t in pair]
            # The robust correction interval uses opposite extremes. An
            # individual charge pair here can be reversed if the shifts are wide.
            delta = enclosed(correction(*terms), allowance)
            if delta is None:
                return None
            current = [averages(i, t-radius, t+radius) for i, t in pair]
            gap = max(worst_gap(a, b) for a, b in zip(*current, strict=True))
            if gap > tolerance:
                return None
            pieces = [list(power_pieces(i, t-radius, t+radius)) for i, t in pair]
            for attempt in range(plan["maximum_power_refinements_per_witness"]+1):
                indexes = [min(range(len(p)), key=lambda j: min(p[j][2])) for p in pieces]
                lower = [min(p[j][2]) for p, j in zip(pieces, indexes, strict=True)]
                upper = [min(min(c[0], c[-1]) for _, _, c in p) for p in pieces]
                if sum(lower) >= target:
                    windows = []
                    for (i, t), ranges, power_lo, power_hi, inner in zip(pair, current, lower, upper, terms, strict=True):
                        start, end = t-radius, t+radius+window
                        v = voltages[i]
                        peak = max(v.at(start), v.at(end), v.interior_peak(start, end))+1
                        need(peak <= cap+1, "all shifted voltages meet the requested cap")
                        if literal:
                            need(peak == literal_max_voltage(traces[i].points, start, end)+1, "literal voltage peak")
                        windows.append({"cell": traces[i].cell, "nominal_start_ms": t, "actual_start_interval_ms": [t-radius, t+radius],
                                        "downshifted_quarter_mean_intervals_A": ranges, "worst_peak_voltage_ticks": peak,
                                        "minimum_mean_power_W": [power_lo, power_hi],
                                        "charge_extremes_Ah": list(inner)})
                    return {"nominal_worst_quarter_gap_A": gap, "correction_interval_Ah": list(delta),
                            "signed_opening_offset_Ah": min(max(Q(0), delta[0]), delta[1]),
                            "pair_minimum_mean_power_W": [sum(lower), sum(upper)], "windows": windows}
                if sum(upper) < target or attempt == plan["maximum_power_refinements_per_witness"]:
                    return None
                i = max(range(2), key=lambda k: upper[k]-lower[k])
                j = indexes[i]
                a, b, _ = pieces[i][j]
                m = Q(a+b, 2)
                pieces[i][j:j+1] = (*power_pieces(pair[i][0], a, m), *power_pieces(pair[i][0], m, b))

        queue = []

        def enqueue(first, second):
            i, a, b = first
            j, c, d = second
            # These endpoints are optimistic over the whole nominal box.
            possible = (charge(j, c+radius)[0]-charge(i, b-radius)[1],
                        charge(j, d-radius)[1]-charge(i, a+radius)[0])
            if enclosed(possible, allowance) is None:
                return
            x = [averages(i, a+s, b+s) for s in shifts]
            y = [averages(j, c+s, d+s) for s in shifts]
            lower = max(interval_distance(r, s) for p, q in product(x, y) for r, s in zip(p, q, strict=True))
            if b-a <= 2*radius and d-c <= 2*radius:
                shared_x, shared_y = averages(i, b-radius, a+radius), averages(j, d-radius, c+radius)
                lower = max(lower, *(worst_gap(r, s) for r, s in zip(shared_x, shared_y, strict=True)))
            if lower > tolerance:
                return
            power = min(power_upper(i, a+s, b+s) for s in shifts)+min(power_upper(j, c+s, d+s) for s in shifts)
            if power >= target:
                heappush(queue, (lower, first, second))

        def clip(box):
            i, a, b = box
            return [(i, max(a, lo), min(b, hi)) for lo, hi in safe[i] if a <= hi and b >= lo]

        hit = candidate(preferred)
        if hit is not None:
            return {"status": "attained", "subdivisions": 0, "initial_competitive_pairs": 0, "witness": hit}, preferred
        for p, q in pairs:
            for first, second in product(clip(p), clip(q)):
                enqueue(first, second)
        initial = len(queue)
        steps = unresolved = 0
        while queue and steps < plan["maximum_subdivisions_per_probe"]:
            _, first, second = heappop(queue)
            for x, y in product(*(sorted({a, Q(a+b, 2), b}) for _, a, b in (first, second))):
                pair = ((first[0], x), (second[0], y))
                hit = candidate(pair)
                if hit is not None:
                    return {"status": "attained", "subdivisions": steps, "initial_competitive_pairs": initial,
                            "witness": hit}, pair
            axis = max((0, 1), key=lambda k: (first, second)[k][2]-(first, second)[k][1])
            i, a, b = (first, second)[axis]
            if a == b:
                unresolved += 1
                continue
            m = Q(a+b, 2)
            for p in ((i, a, m), (i, m, b)):
                enqueue(p, second) if axis == 0 else enqueue(first, p)
            steps += 1
        remaining = unresolved+len(queue)
        return {"status": "unresolved" if remaining else "excluded", "subdivisions": steps,
                "initial_competitive_pairs": initial, "remaining_boxes": remaining}, preferred

    low, high = 0, plan["maximum_radius_ticks"]
    probes = []

    def probe(n, preferred):
        card, pair = decide(n, preferred)
        probes.append({"radius_ticks": n, "radius_ms": n*tick, **card})
        return card["status"], pair

    status, seed = probe(low, seed)
    need(status == "attained", "inherited zero-jitter witness still qualifies")
    status, seed = probe(high, seed)
    if status == "attained":
        low, high = high, None
    elif status == "unresolved":
        high = None
    else:
        while high-low > 1:
            mid = (low+high)//2
            status, seed = probe(mid, seed)
            if status == "unresolved":
                break
            if status == "attained":
                low = mid
            else:
                high = mid
    return {"start_pieces": len(parts), "nominal_candidate_pairs": len(pairs), "attained_radius_ticks": low,
            "excluded_radius_ticks": high, "grid_maximum_closed": high == low+1, "probes": probes}


def build(plan, inputs, origin, old, marker, literal=False):
    tick = Q(origin["voltage_tick_V"])
    bias_v, bias_i = Q(origin["voltage_bias_bound_V"]), Q(origin["current_bias_bound_A"])
    tolerance = Q(origin["tolerance_A"])-2*bias_i
    base, reserve = Q(origin["base_pack_terminal_requirement_W"]), Q(origin["reserve_W"])
    need(2*bias_v == tick and tolerance > 0, "same static corners")
    archive = downward_traces(inputs, bias_v/tick, bias_i*I_SCALE, literal)
    by_name = {r["name"]: t for r, t in zip(inputs[2], archive, strict=True)}
    traces = [local_trace(by_name[r["source_name"]], i) for i, r in enumerate(origin["traces"])]
    prefixes = [r["prefix"]["discharge"] for r in origin["traces"]]
    need([t.cell for t in traces] == [1, 2] and sum(len(t.points) for t in traces) == origin["post_2c_samples"]
         and all(p["stop_ms"] == t.model.times[0] for p, t in zip(prefixes, traces, strict=True))
         and all(i >= 0 for t in traces for _, _, i in t.points), "same monotone post-2C phases")
    coordinates = [ChargeCoordinate(t, p, bias_i, literal) for t, p in zip(traces, prefixes, strict=True)]
    cases = []
    for cap, (allowance, role) in product(plan["caps_ticks"], plan["corners"]):
        prior = next(r for r in old["cases"] if (r["allowance_mAh"], r["power_role"]) == (allowance, role))
        required = base + (reserve if role == "dispatch_with_reserve" else 0)
        need(prior["grid_minimum_closed"] and prior["first_attained_cap_ticks"] <= cap
             and Q(prior["required_terminal_W"]) == required, "pinned seed for every timing case")
        seed = tuple((i, Q(w["start_ms"])) for i, w in enumerate(prior["witness"]["windows"]))
        result = scan(plan, traces, coordinates, cap-1, required/plan["count"], tolerance, Q(allowance, 1000), seed, literal)
        cases.append({"cap_ticks": cap, "allowance_mAh": allowance, "power_role": role, "required_terminal_W": required, **result})
        print(f"Checked {cap} ticks at {allowance} mAh: {result['attained_radius_ticks']}, {result['excluded_radius_ticks']}",
              file=sys.stderr, flush=True)
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V", "tolerance_A",
              "base_pack_terminal_requirement_W", "reserve_W", "post_2c_samples", "preceding_discharge_label_C")
    return marker | {k: origin[k] for k in fields} | {"count": plan["count"], "radius_tick_ms": plan["radius_tick_ms"], "cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(), "fresh offset-jitter study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned offset-jitter method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first, marker)
        claim(STUDY, build(*inputs, marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned offset-jitter result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == STUDY.read_bytes(), "same certified radii and attaining windows")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                    "cases": len(result["cases"]), "post_2c_samples": result["post_2c_samples"],
                                    "closed_grid_maxima": sum(r["grid_maximum_closed"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
