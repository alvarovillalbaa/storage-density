"""Minimize the opening-charge allowance at each fixed timing radius."""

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
PARENT = HERE.with_name("hakadi-charge-2c-offset-jitter-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-offset-jitter-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"
TIMING_SEED = HERE.with_name("hakadi-charge-2c-jitter-v1") / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_offset_jitter as parent
from run_offset_jitter import (
    ChargeCoordinate, CurrentSignal, I_SCALE, MICRO, RollingVoltage, allowed_starts, claim, controls, correction,
    difference_floor, digest, downward_traces, emit, interval_distance, literal_max_voltage, literal_starts,
    local_trace, mean_interval, need, preparation, read, widened_pairs, window_key, worst_gap,
)


def bind():
    plan = read(HERE / "protocol.json")
    proof = read(RECEIPT)
    pin = plan["offset_jitter_verification_sha256"]
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"] and
         proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified opening-allowance timing evidence")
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
    need(digest(parent.FREEZE) == proof["freeze_sha256"] and read(parent.FREEZE) == frozen
         and digest(parent.STUDY) == proof["study_sha256"], "same frozen timing study")
    need(plan["count"] == old["count"] and plan["radius_tick_ms"] == old["radius_tick_ms"]
         and sorted({c for c, _ in plan["cap_and_radius_ticks"]}) == old["caps_ticks"]
         and str(TIMING_SEED.relative_to(ROOT)) in sources, "same traces, caps and radius units")
    files = ("README.md", "protocol.json", "run_jitter_allowance.py")
    freeze = {"study": plan["study"], "source_sha256": sources, "files_sha256": {n: digest(HERE/n) for n in files}}
    return plan, inputs, origin, read(parent.STUDY), read(TIMING_SEED), freeze


def closest(interval):
    lo, hi = interval
    return min(max(Q(0), lo), hi) if lo <= hi else None


class Cover:
    def __init__(self, plan, traces, coordinates, cap, target, tolerance, literal):
        self.plan, self.traces, self.coordinates = plan, traces, coordinates
        self.cap, self.tolerance, self.literal = cap, tolerance, literal
        self.signals = [CurrentSignal(trace, literal) for trace in traces]
        self.voltages = [RollingVoltage(trace, literal) for trace in traces]
        self.window = traces[0].model.window
        self.quarter = self.window//4
        domain_fn = literal_starts if literal else allowed_starts
        self.domains = [domain_fn(trace.points, cap-1, self.window) for trace in traces]
        min_micro = ceil(MICRO*target)
        parts = preparation(traces, cap-1, min_micro, domain_fn, literal)
        self.start_pieces = len(parts)
        self.pairs = sorted({(window_key(p.base), window_key(q.base))
                             for p, q in widened_pairs(parts, tolerance, plan["outer_current_units_per_A"], min_micro, literal)
                             if difference_floor(p, q) <= tolerance
                             and self.upper(*window_key(p.base))+self.upper(*window_key(q.base)) >= target})

    @lru_cache(maxsize=16384)
    def averages(self, i, a, b):
        q = self.quarter
        return tuple(mean_interval(self.traces[i].model, self.signals[i], a+k*q, b+k*q, q, self.literal) for k in range(4))

    @lru_cache(maxsize=16384)
    def polynomial(self, i, a, b):
        trace = self.traces[i]
        edges = (a, *trace.grid[bisect_right(trace.grid, a):bisect_left(trace.grid, b)], b)
        return tuple((left, right, controls(trace.model.power, left, right, self.literal)) for left, right in pairwise(edges))

    def upper(self, i, a, b):
        return max(max(c) for _, _, c in self.polynomial(i, a, b))

    @lru_cache(maxsize=16384)
    def charge(self, i, t):
        return self.coordinates[i].admissible(t, t)

    def attainable(self, pair, radius, target, interval, chosen, current, gap):
        pieces = [list(self.polynomial(i, t-radius, t+radius)) for i, t in enumerate(pair)]
        for attempt in range(self.plan["maximum_power_refinements_per_witness"]+1):
            indexes = [min(range(len(p)), key=lambda j: min(p[j][2])) for p in pieces]
            lower = [min(p[j][2]) for p, j in zip(pieces, indexes, strict=True)]
            upper = [min(min(c[0], c[-1]) for _, _, c in p) for p in pieces]
            if sum(lower) >= target:
                windows = []
                for i, t in enumerate(pair):
                    a, b = t-radius, t+radius+self.window
                    v = self.voltages[i]
                    peak = max(v.at(a), v.at(b), v.interior_peak(a, b))+1
                    need(peak <= self.cap, "all shifted voltages meet cap")
                    if self.literal:
                        need(peak == literal_max_voltage(self.traces[i].points, a, b)+1, "literal voltage peak")
                    windows.append({"cell": self.traces[i].cell, "nominal_start_ms": t, "actual_start_interval_ms": [t-radius, t+radius],
                                    "downshifted_quarter_mean_intervals_A": current[i], "worst_peak_voltage_ticks": peak,
                                    "minimum_mean_power_W": [lower[i], upper[i]],
                                    "charge_extremes_Ah": [self.charge(i, t+radius)[0], self.charge(i, t-radius)[1]]})
                return {"signed_opening_offset_Ah": chosen, "correction_interval_Ah": list(interval),
                        "pair_minimum_mean_power_W": [sum(lower), sum(upper)], "nominal_worst_quarter_gap_A": gap, "windows": windows}
            if sum(upper) < target or attempt == self.plan["maximum_power_refinements_per_witness"]:
                return None
            i = max(range(2), key=lambda k: upper[k]-lower[k])
            j = indexes[i]
            a, b, _ = pieces[i][j]
            m = Q(a+b, 2)
            pieces[i][j:j+1] = (*self.polynomial(i, a, m), *self.polynomial(i, m, b))

    def solve(self, radius, target, seeds):
        unit = Q(self.plan["allowance_tick_mAh"])/1000
        shifts = tuple(dict.fromkeys((-radius, radius, Q(0))))
        safe = [[(lo+radius, hi-radius) for lo, hi in domain if hi-lo >= 2*radius] for domain in self.domains]
        queue = []
        best = None

        def candidate(pair):
            nonlocal best
            if not all(any(lo <= t <= hi for lo, hi in safe[i]) for i,t in enumerate(pair)):
                return
            terms = [(self.charge(i, t+radius)[0], self.charge(i, t-radius)[1]) for i,t in enumerate(pair)]
            interval = correction(*terms)
            d = closest(interval)
            if d is None or (best is not None and abs(d) >= best[1]):
                return
            current = [self.averages(i, t-radius, t+radius) for i,t in enumerate(pair)]
            gap = max(worst_gap(a, b) for a,b in zip(*current, strict=True))
            if gap > self.tolerance:
                return
            card = self.attainable(pair, radius, target, interval, d, current, gap)
            if card is not None:
                best = ceil(abs(d)/unit), abs(d), card

        def enqueue(first, second):
            i, a, b = first
            j, c, d = second
            optimistic = (self.charge(j, c+radius)[0]-self.charge(i, b-radius)[1],
                          self.charge(j, d-radius)[1]-self.charge(i, a+radius)[0])
            nearest = closest(optimistic)
            if nearest is None:
                return
            tick = ceil(abs(nearest)/unit)
            if best is not None and tick >= best[0]:
                return
            x = [self.averages(i, a+s, b+s) for s in shifts]
            y = [self.averages(j, c+s, d+s) for s in shifts]
            low = max(interval_distance(r, s) for p,q in product(x, y) for r,s in zip(p, q, strict=True))
            if b-a <= 2*radius and d-c <= 2*radius:
                xa, ya = self.averages(i, b-radius, a+radius), self.averages(j, d-radius, c+radius)
                low = max(low, *(worst_gap(r, s) for r,s in zip(xa, ya, strict=True)))
            if low > self.tolerance:
                return
            power = min(self.upper(i, a+s, b+s) for s in shifts)+min(self.upper(j, c+s, d+s) for s in shifts)
            if power >= target:
                heappush(queue, (tick, low, first, second))

        def clip(box):
            i, a, b = box
            return [(i, max(a, lo), min(b, hi)) for lo,hi in safe[i] if a <= hi and b >= lo]

        for seed in seeds:
            candidate(seed)
        need(best is not None, "registered case has an inherited admissible seed")
        for p,q in self.pairs:
            for first, second in product(clip(p), clip(q)):
                enqueue(first, second)
        initial = len(queue)
        steps = 0
        unresolved = []
        while queue and queue[0][0] < best[0] and steps < self.plan["maximum_subdivisions_per_case"]:
            lower, _, first, second = heappop(queue)
            for x,y in product(*(sorted({a, Q(a+b, 2), b}) for _,a,b in (first, second))):
                candidate((x, y))
            if lower >= best[0]:
                continue
            axis = max((0, 1), key=lambda k: (first, second)[k][2]-(first, second)[k][1])
            i, a, b = (first, second)[axis]
            if a == b:
                unresolved.append(lower)
                continue
            m = Q(a+b, 2)
            for part in ((i, a, m), (i, m, b)):
                enqueue(part, second) if axis == 0 else enqueue(first, part)
            steps += 1
        winners = [q[0] for q in queue if q[0] < best[0]] + [x for x in unresolved if x < best[0]]
        lower = min(winners, default=best[0])
        return {"last_excluded_allowance_ticks": lower-1, "first_attained_allowance_ticks": best[0],
                "grid_minimum_closed": lower == best[0], "initial_competitive_pairs": initial,
                "subdivisions": steps, "remaining_competitive_boxes": len(winners), "witness": best[2]}


def reconstruct(inputs, origin, literal):
    tick = Q(origin["voltage_tick_V"])
    bias_v, bias_i = Q(origin["voltage_bias_bound_V"]), Q(origin["current_bias_bound_A"])
    tolerance = Q(origin["tolerance_A"])-2*bias_i
    need(2*bias_v == tick and tolerance > 0, "same static corners")
    archive = downward_traces(inputs, bias_v/tick, bias_i*I_SCALE, literal)
    by_name = {r["name"]: t for r,t in zip(inputs[2], archive, strict=True)}
    traces = [local_trace(by_name[r["source_name"]], i) for i,r in enumerate(origin["traces"])]
    prefixes = [r["prefix"]["discharge"] for r in origin["traces"]]
    need([t.cell for t in traces] == [1, 2] and sum(len(t.points) for t in traces) == origin["post_2c_samples"]
         and all(p["stop_ms"] == t.model.times[0] for p,t in zip(prefixes, traces, strict=True))
         and all(i >= 0 for t in traces for _,_,i in t.points), "same monotone phases")
    return traces, [ChargeCoordinate(t, p, bias_i, literal) for t,p in zip(traces, prefixes, strict=True)], tolerance


def build(plan, inputs, origin, old, wide, marker, literal=False):
    traces, coordinates, tolerance = reconstruct(inputs, origin, literal)
    base, reserve = Q(origin["base_pack_terminal_requirement_W"]), Q(origin["reserve_W"])
    n = plan["count"]
    seeds_by_cap = {c: set() for c, _ in plan["cap_and_radius_ticks"]}
    for source in (old, wide):
        for r in source["cases"]:
            for p in r["probes"]:
                if r.get("count", n) != n or p["status"] != "attained":
                    continue
                w = p["witness"]
                pair = tuple(Q(z["nominal_start_ms"]) for z in (w["windows"] if isinstance(w, dict) else w))
                for cap, seeds in seeds_by_cap.items():
                    if Q(r["cap_ticks"]) <= cap:
                        seeds.add(pair)
    cases = []
    cover = None
    for cap, r in plan["cap_and_radius_ticks"]:
        if cover is None or cap != cover.cap:
            Cover.averages.cache_clear()
            Cover.polynomial.cache_clear()
            Cover.charge.cache_clear()
            cover = Cover(plan, traces, coordinates, cap, base/n, tolerance, literal)
        radius = r*Q(plan["radius_tick_ms"])
        seeds = seeds_by_cap[cap]
        first = cover.solve(radius, base/n, sorted(seeds))
        seed = tuple(w["nominal_start_ms"] for w in first["witness"]["windows"])
        seeds.add(seed)
        inherited = first["witness"]["pair_minimum_mean_power_W"][0]*n >= base+reserve
        second = first if inherited else cover.solve(radius, (base+reserve)/n, sorted(seeds))
        for role, watts, result, reused in ("dispatch", base, first, False), ("dispatch_with_reserve", base+reserve, second, inherited):
            cases.append({"cap_ticks": cap, "radius_ticks": r, "radius_ms": radius, "power_role": role, "required_terminal_W": watts,
                          "base_proof_covers_reserve": reused, "start_pieces": cover.start_pieces, **result})
        print(f"Checked {cap} cap ticks at {radius} ms: {first['first_attained_allowance_ticks']}, {second['first_attained_allowance_ticks']}",
              file=sys.stderr, flush=True)
    common = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V", "tolerance_A",
              "base_pack_terminal_requirement_W", "reserve_W", "post_2c_samples", "preceding_discharge_label_C")
    return marker | {k: origin[k] for k in common} | {"count": n, "radius_tick_ms": plan["radius_tick_ms"],
                                                     "allowance_tick_mAh": plan["allowance_tick_mAh"], "cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(), "fresh timing-allowance study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned timing-allowance method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first, marker)
        claim(STUDY, build(*inputs, marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned timing-allowance result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == STUDY.read_bytes(), "same certified allowances and attaining windows")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                    "cases": len(result["cases"]), "post_2c_samples": result["post_2c_samples"],
                                    "closed_grid_minima": sum(r["grid_minimum_closed"] for r in result["cases"]),
                                    "base_transfers": sum(r["base_proof_covers_reserve"] for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
