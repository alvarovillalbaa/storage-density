"""Certify a radius for independent start offsets on two Hakadi traces."""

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
PREVIOUS = HERE.with_name("hakadi-charge-rolling-span-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-rolling-span-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PREVIOUS))
import run_rolling_span as prior
from run_rolling_span import (
    CurrentSignal, I_SCALE, MICRO, RollingVoltage, allowed_starts, claim,
    difference_floor, digest, downward_traces, emit, interval_distance,
    literal_max_voltage, literal_starts, mean_interval, need, preparation,
    read, widened_pairs, window_key,
)


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["rolling_span_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified duration-grid results")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected,
             "confined verified input")
    _, inputs, _, method = prior.bind()
    before = PREVIOUS / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method, "same duration-grid result")
    files = ("protocol.json", "README.md", "run_start_jitter.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return plan, inputs, read(before), freeze


def controls(model, a, b, literal):
    p, dp = model.mark(a)
    q, dq = model.mark(b)
    third = Q(b-a, 3)
    if literal:
        x, y = model.mean(a+third), model.mean(b-third)
        return p, (18*x-9*y-5*p+2*q)/6, (18*y-9*x-5*q+2*p)/6, q
    return p, p+third*dp, q-third*dq, q


def worst_gap(first, second):
    return max(first[1]-second[0], second[1]-first[0])


def scan(plan, traces, cap, target, tolerance, seed, literal):
    signals = [CurrentSignal(trace, literal) for trace in traces]
    voltage = [RollingVoltage(trace, literal) for trace in traces]
    window = traces[0].model.window
    quarter = window//4
    tick = Q(plan["radius_tick_ms"])
    domain_fn = literal_starts if literal else allowed_starts
    domains = [domain_fn(trace.points, cap, window) for trace in traces]
    minimum = ceil(MICRO*target)
    parts = preparation(traces, cap, minimum, domain_fn, literal)

    @lru_cache(maxsize=32768)
    def averages(i, a, b):
        return tuple(mean_interval(traces[i].model, signals[i], a+k*quarter, b+k*quarter, quarter, literal)
                     for k in range(4))

    @lru_cache(maxsize=32768)
    def power_pieces(i, a, b):
        trace = traces[i]
        knots = trace.grid[bisect_right(trace.grid, a):bisect_left(trace.grid, b)]
        return tuple((left, right, controls(trace.model.power, left, right, literal))
                     for left, right in pairwise((a, *knots, b)))

    @lru_cache(maxsize=32768)
    def power_upper(i, a, b):
        return max(max(c) for _, _, c in power_pieces(i, a, b))

    pairs = sorted({
        (window_key(p.base), window_key(q.base))
        for p, q in widened_pairs(parts, tolerance, plan["outer_current_units_per_A"], minimum, literal)
        if difference_floor(p, q) <= tolerance
        and power_upper(*window_key(p.base)) + power_upper(*window_key(q.base)) >= target
    })

    def decide(radius_ticks, preferred):
        radius = radius_ticks*tick
        offsets = tuple(dict.fromkeys((-radius, radius, Q(0))))
        safe = [[(lo+radius, hi-radius) for lo, hi in domain if hi-lo >= 2*radius] for domain in domains]

        def all_shifts_allowed(i, a, b):
            return any(lo <= a <= b <= hi for lo, hi in safe[i])

        def candidate(pair):
            if not all(all_shifts_allowed(i, t, t) for i, t in pair):
                return None
            current = [averages(i, t-radius, t+radius) for i, t in pair]
            gap = max(worst_gap(a, b) for a, b in zip(*current, strict=True))
            if gap > tolerance:
                return None
            # Refine only when the power enclosure straddles the floor.
            pieces = [list(power_pieces(i, t-radius, t+radius)) for i, t in pair]
            for attempt in range(plan["maximum_power_refinements_per_witness"]+1):
                bottlenecks = [min(range(len(row)), key=lambda idx: min(row[idx][2])) for row in pieces]
                lower = [min(row[idx][2]) for row, idx in zip(pieces, bottlenecks, strict=True)]
                upper = [min(min(c[0], c[-1]) for _, _, c in row) for row in pieces]
                if sum(lower) >= target:
                    windows = []
                    for (i, t), ranges, lo, hi in zip(pair, current, lower, upper, strict=True):
                        start, end = t-radius, t+radius+window
                        v = voltage[i]
                        peak = max(v.at(start), v.at(end), v.interior_peak(start, end))
                        need(peak <= cap, "complete shifted window supports cap")
                        if literal:
                            need(peak == literal_max_voltage(traces[i].points, start, end),
                                 "direct shifted voltage peak")
                        windows.append({"trace_index": i, "nominal_start_ms": t,
                                        "actual_start_interval_ms": [t-radius, t+radius],
                                        "worst_mean_power_enclosure_W": [lo, hi],
                                        "downshifted_quarter_mean_intervals_A": ranges,
                                        "downshifted_peak_voltage_ticks": peak})
                    return {"nominal_worst_quarter_gap_A": gap, "pair_worst_mean_power_enclosure_W":
                            [sum(lower), sum(upper)], "witness": windows}
                if sum(upper) < target or attempt == plan["maximum_power_refinements_per_witness"]:
                    return None
                axis = max(range(2), key=lambda k: upper[k]-lower[k])
                idx = bottlenecks[axis]
                a, b, _ = pieces[axis][idx]
                mid = Q(a+b, 2)
                pieces[axis][idx:idx+1] = (*power_pieces(pair[axis][0], a, mid),
                                          *power_pieces(pair[axis][0], mid, b))

        queue = []

        def enqueue(first, second):
            i, a, b = first
            j, c, d = second
            x = [averages(i, a+s, b+s) for s in offsets]
            y = [averages(j, c+s, d+s) for s in offsets]
            lower = max(interval_distance(r, s) for p, q in product(x, y)
                        for r, s in zip(p, q, strict=True))
            if b-a <= 2*radius and d-c <= 2*radius:
                shared_x = averages(i, b-radius, a+radius)
                shared_y = averages(j, d-radius, c+radius)
                lower = max(lower, *(worst_gap(r, s) for r, s in zip(shared_x, shared_y, strict=True)))
            if lower > tolerance:
                return
            upper = (min(power_upper(i, a+s, b+s) for s in offsets)
                     + min(power_upper(j, c+s, d+s) for s in offsets))
            if upper >= target:
                heappush(queue, (lower, first, second))

        def clip(box):
            i, a, b = box
            return [(i, max(a, lo), min(b, hi)) for lo, hi in safe[i] if a <= hi and b >= lo]

        hit = candidate(preferred)
        if hit is not None:
            return {"status": "attained", "subdivisions": 0, "initial_competitive_pairs": 0, **hit}, preferred
        for p, q in pairs:
            for first, second in product(clip(p), clip(q)):
                enqueue(first, second)
        initial = len(queue)
        refinements = 0
        unresolved_points = 0
        while queue and refinements < plan["maximum_subdivisions_per_probe"]:
            _, first, second = heappop(queue)
            samples = [sorted({a, Q(a+b, 2), b}) for _, a, b in (first, second)]
            for x, y in product(*samples):
                pair = ((first[0], x), (second[0], y))
                hit = candidate(pair)
                if hit is not None:
                    return {"status": "attained", "subdivisions": refinements,
                            "initial_competitive_pairs": initial, **hit}, pair
            if first[2]-first[1] < second[2]-second[1]:
                j, c, d = second
                middle = Q(c+d, 2)
                enqueue(first, (j, c, middle))
                enqueue(first, (j, middle, d))
            else:
                i, a, b = first
                if a == b:
                    unresolved_points += 1
                    continue
                middle = Q(a+b, 2)
                enqueue((i, a, middle), second)
                enqueue((i, middle, b), second)
            refinements += 1
        remaining = len(queue)+unresolved_points
        return {"status": "unresolved" if remaining else "excluded", "subdivisions": refinements,
                "initial_competitive_pairs": initial, "remaining_boxes": remaining}, preferred

    probes = []

    def probe(n, preferred):
        result, pair = decide(n, preferred)
        probes.append({"radius_ticks": n, "radius_ms": n*tick, **result})
        return result["status"], pair

    status, seed = probe(0, seed)
    need(status == "attained", "inherited zero-offset witness")
    low, high = 0, plan["maximum_radius_ticks"]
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
    return {"start_pieces": len(parts), "nominal_candidate_pairs": len(pairs),
            "attained_radius_ticks": low, "excluded_radius_ticks": high,
            "grid_maximum_closed": high == low+1 or low == plan["maximum_radius_ticks"], "probes": probes}


def build(plan, inputs, previous, marker, literal=False):
    total = Q(previous["base_pack_terminal_requirement_W"])
    reserve = Q(previous["reserve_W"])
    tick = Q(previous["voltage_tick_V"])
    voltage_bias = Q(previous["voltage_bias_bound_V"])
    current_bias = Q(previous["current_bias_bound_A"])
    allowance = 2*current_bias
    tolerance = Q(previous["tolerance_A"])
    need(2*voltage_bias == tick and 0 < allowance < tolerance, "same translated cap and current allowance")
    traces = downward_traces(inputs, voltage_bias/tick, current_bias*I_SCALE, literal)
    samples = sum(len(t.points) for t in traces)
    need(samples == previous["source_samples"], "same archive sample count")
    cases = []
    for row in previous["cases"]:
        n, cap = row["count"], row["cap_ticks"]
        full = next(r for r in row["grid"] if r["span_ms"] == previous["charge_window_ms"])
        seed = tuple((w["trace_index"], Q(w["start_ms"])) for w in full["witness"])
        need([traces[i].cell for i, _ in seed] == [1, 2], "one window per recorded cell")
        target = (total+reserve)/n
        need(target == Q(row["required_pair_W"]), "same pair power floor")
        proof = scan(plan, traces, cap-1, target, tolerance-allowance, seed, literal)
        cases.append({"count": n, "cap_ticks": cap, "required_pair_W": target, **proof})
        print(f"Checked {n} strings at {cap} ticks: radius tick bounds "
              f"{proof['attained_radius_ticks']}, {proof['excluded_radius_ticks']}", file=sys.stderr, flush=True)
    inherited = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "source_samples", "tolerance_A",
                 "voltage_bias_bound_V", "current_bias_bound_A", "base_pack_terminal_requirement_W", "reserve_W")
    return marker | {k: previous[k] for k in inherited} | {"radius_tick_ms": plan["radius_tick_ms"],
                     "maximum_radius_ticks": plan["maximum_radius_ticks"], "cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh start-offset study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned start-offset method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned start-offset result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same radius brackets and witnesses")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "source_samples": result["source_samples"], "cases_checked": len(result["cases"]),
                                      "closed_maximum_radii": sum(r["grid_maximum_closed"] for r in result["cases"]),
                                      "radius_probes": sum(len(r["probes"]) for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
