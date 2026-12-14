"""Re-optimize nominal starts for shared timing uncertainty."""

import argparse
from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import product
from math import ceil, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-shared-clock-v1.0.1")
RECEIPT = OWNER / "docs/results/2026/12-04/hakadi-charge-2c-shared-clock-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0, str(PREVIOUS))
import run_shared_clock as fixed
from run_jitter_allowance import Cover, allowed_starts, claim, digest, emit, literal_max_voltage, literal_starts, need, read
from run_rolling_gap import value


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["fixed_pair_verification_sha256"]
    audit = receipt["independent_audit"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == audit["status"] == "PASS"
         and audit["study_sha256"] == receipt["study_sha256"], "verified fixed-start predecessor")
    _, inputs, origin, _, method = fixed.bind()
    need(read(fixed.FREEZE) == method and digest(fixed.FREEZE) == receipt["freeze_sha256"]
         and digest(fixed.STUDY) == receipt["study_sha256"], "same frozen fixed-start study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, want in sources.items():
        src = ROOT / path
        need(src.resolve() == src and (src.is_relative_to(OWNER) or path in method["source_sha256"])
             and digest(src) == want, "confined pinned sources")
    names = ("README.md", "protocol.json", "run_retimed_clock.py")
    freeze = {"study": plan["study"], "source_sha256": sources, "files_sha256": {n: digest(HERE/n) for n in names}}
    return plan, inputs, origin, read(fixed.STUDY), freeze


def test_shifts(radius, width, literal):
    borders = fixed.literal_edges if literal else fixed.edges_in_strip
    corners = {p for line in borders(-radius, radius, -radius, radius, width) for p in line}
    return ((Q(0), Q(0)), *sorted(corners))


def voltage_clip(domains, boxes, radius):
    safe = [[(lo+radius, hi-radius) for lo, hi in domain if hi-lo >= 2*radius] for domain in domains]
    ends = [[hi for _, hi in row] for row in safe]

    def pieces(i, a, b):
        j = bisect_left(ends[i], a)
        while j < len(safe[i]) and safe[i][j][0] <= b:
            lo, hi = safe[i][j]
            yield i, max(a, lo), min(b, hi)
            j += 1

    for first, second in boxes:
        yield from product(pieces(*first), pieces(*second))


class Search:
    def __init__(self, cover, allowance, target, bias, tick):
        self.cover, self.allowance, self.target, self.bias, self.tick = cover, allowance, target, bias, tick

    def witness(self, pair, radius, width, shifts):
        c = self.cover
        # Point samples are inexpensive and imply exact necessary conditions.
        for u, v in shifts:
            x, y = pair[0]+u, pair[1]+v
            a, b = c.averages(0, x, x), c.averages(1, y, y)
            if max(abs(p[0]-q[0]) for p,q in zip(a,b,strict=True)) > c.tolerance:
                return None, ((u, v),)
        all_means = []
        for index in range(4):
            offset = index*c.quarter
            means = [tuple(fixed.pieces(t.model.times, s, radius, (offset, offset+c.quarter),
                                        lambda x: value(t.model, x+offset, c.quarter, c.literal)))
                     for t,s in zip(c.traces, pair, strict=True)]
            all_means.append(fixed.extrema(*means, width, c.literal))
        gap, quarter, u, v = max((abs(gap), k, u, v) for k, ends in enumerate(all_means) for gap,u,v in ends)
        if gap > c.tolerance:
            return None, ((u, v),)
        coords = [[tuple(fixed.pieces(trace.model.times, start, radius, (0,), lambda t: c.charge(i, t)[j]))
                   for j in (0, 1)] for i,(trace,start) in enumerate(zip(c.traces, pair, strict=True))]
        low_at, x, y = fixed.extrema(coords[0][1], coords[1][0], width, c.literal)[0]
        high_at, z, w = fixed.extrema(coords[0][0], coords[1][1], width, c.literal)[1]
        low, high = -low_at, -high_at
        lo, hi = max(low, -self.allowance), min(high, self.allowance)
        if lo > hi:
            return None, ((x, y), (z, w))
        power = sum(min(min(coeffs) for _,_,coeffs in c.polynomial(i, t-radius, t+radius))
                    for i,t in enumerate(pair))
        if power < self.target:
            return None, ()
        peak = []
        for t, trace, voltage in zip(pair, c.traces, c.voltages, strict=True):
            l, r = t-radius, t+radius+c.window
            maximum = (literal_max_voltage(trace.points, l, r) if c.literal
                       else max(voltage.at(l), voltage.at(r), voltage.interior_peak(l, r)))
            peak.append(maximum+1)
        return {"starts_ms": pair, "worst_quarter_gap_A_with_bias": gap+2*self.bias, "worst_quarter": quarter+1,
                "worst_gap_shifts_ms": [u, v], "correction_interval_Ah": [low, high],
                "signed_opening_offset_Ah": min(max(Q(0), lo), hi), "worst_voltage_V_with_bias": max(peak)*self.tick,
                "pair_terminal_power_lower_W": power}, ()

    def probe(self, radius, fraction, domains, cap, seeds, limit, minimum_width):
        cover = self.cover
        width = 2*radius*(1-fraction)
        shifts = test_shifts(radius, width, cover.literal)
        counts = Counter()
        queue = []

        def verify(pair):
            if not all(any(lo+radius <= start <= hi-radius for lo, hi in intervals)
                       for start, intervals in zip(pair, domains, strict=True)):
                return None, ()
            result, extra = self.witness(pair, radius, width, shifts)
            if result:
                need(result["worst_voltage_V_with_bias"] <= cap*self.tick, "eroded voltage domain covers witness")
            return result, extra

        def record(status, witness=None):
            return {"status": status, "radius_ms": radius, "witness": witness, "excluded_rectangles": dict(counts),
                    "subdivisions": splits, "remaining_rectangles": len(queue)}

        # Cheap bounds share cached endpoints across nominal pairs.
        def exclusion(first, second, check_shifts):
            _, a, b = first
            _, c, d = second
            least, most = -self.allowance, self.allowance
            for u, v in check_shifts:
                x, y = cover.averages(0, a+u, b+u), cover.averages(1, c+v, d+v)
                gap = max(max(l1-h2,l2-h1) for (l1,h1),(l2,h2) in zip(x,y,strict=True))
                if gap > cover.tolerance:
                    return "quarter_current"
                least = max(least, cover.charge(1, c+v)[0]-cover.charge(0, b+u)[1])
                most = min(most, cover.charge(1, d+v)[1]-cover.charge(0, a+u)[0])
                if least > most:
                    return "opening_charge"
                if cover.upper(0, a+u, b+u)+cover.upper(1, c+v, d+v) < self.target:
                    return "terminal_power"
            return None

        def enqueue(first, second, hints=()):
            reason = exclusion(first, second, tuple(dict.fromkeys((*hints, *shifts))))
            if reason:
                counts[reason] += 1
            else:
                heappush(queue, (-max(first[2]-first[1],second[2]-second[1]), first, second))

        splits = 0
        for pair in seeds:
            result, _ = verify(pair)
            if result:
                return record("attained", result)
        for first,second in voltage_clip(domains, cover.pairs, radius):
            enqueue(first, second)
        initial = len(queue)
        unresolved = 0
        while queue and splits < limit:
            _, first, second = heappop(queue)
            pair = tuple(Q(a+b, 2) for _,a,b in (first,second))
            result, hints = verify(pair)
            if result:
                return record("attained", result) | {"initial_rectangles": initial}
            axis = 0 if first[2]-first[1] >= second[2]-second[1] else 1
            i, a, b = (first,second)[axis]
            reason = exclusion(first, second, hints) if hints else None
            if reason:
                counts[reason] += 1
                continue
            if b-a <= minimum_width:
                unresolved += 1
                continue
            m = pair[axis]
            for part in ((i,a,m),(i,m,b)):
                enqueue(part,second,hints) if axis == 0 else enqueue(first,part,hints)
            splits += 1
        remaining = unresolved+len(queue)
        return record("unresolved" if remaining else "excluded") | {"initial_rectangles": initial,
                                                                     "remaining_rectangles": remaining}


def search_grid(probe, lo, hi, starter, terminal):
    rows = {lo: starter, hi: terminal}

    def at(k):
        if k not in rows:
            rows[k] = probe(k)
        return rows[k]

    if terminal["status"] == "attained":
        return terminal, None, list(rows.values())
    # Each search can proceed past an unresolved point without claiming its status.
    def boundary(status):
        a, b = lo, hi
        while b-a > 1:
            k = (a+b)//2
            matched = at(k)["status"] == status
            if matched == (status == "attained"):
                a = k
            else:
                b = k
        return a if status == "attained" else b

    boundary("attained")
    if terminal["status"] == "excluded":
        boundary("excluded")
    first = min((k for k in rows if rows[k]["status"] == "excluded"), default=None)
    last = max(k for k in rows if rows[k]["status"] == "attained")
    need(first is None or last < first, "consistent monotone timing bracket")
    return rows[last], rows[first] if first is not None else None, [rows[k] for k in sorted(rows)]


def build(plan, inputs, origin, source, marker, literal=False):
    traces, coordinates, tolerance = fixed.reconstruct(inputs, origin, literal)
    target = (Q(source["base_pack_terminal_requirement_W"])+Q(source["reserve_W"]))/source["count"]
    cap_volts = sorted({Q(c["cap_V"]) for c in source["cases"]})
    tick = Q(source["voltage_tick_V"])
    cover = Cover(plan, traces, coordinates, cap_volts[-1]/tick, target, tolerance, literal)
    seed = tuple(map(Q, source["nominal_starts_ms"]))
    search = Search(cover, Q(source["opening_allowance_mAh"],1000), target, Q(source["current_bias_bound_A"]), tick)
    step = Q(plan["radius_step_ms"])
    anchor, independent_limit = (Q(r["radius_ms"]) for r in source["independent_anchors"])
    fractions = list(map(Q, plan["shared_fractions"]))
    rows = []
    domain_fn = literal_starts if literal else allowed_starts
    for cap_volt in cap_volts:
        cap = cap_volt/tick
        domains = [domain_fn(trace.points, cap-1, cover.window) for trace in traces]
        # The independent fixed pair seeds every mixed arm at the floor of its exact radius.
        seeds = {seed}
        for fraction in fractions:
            lo = floor(anchor/step)
            uniform_limit = independent_limit/(1-fraction) if fraction < 1 else None
            hi = ceil((uniform_limit or Q(plan["common_only_limit_ms"]))/step)

            def at(k):
                result = search.probe(k*step, fraction, domains, cap, sorted(seeds),
                                      plan["maximum_subdivisions_per_probe"], Q(plan["minimum_box_width_ms"]))
                if result["witness"]:
                    seeds.add(result["witness"]["starts_ms"])
                print(f"{cap_volt} V, shared={fraction}, radius={k*step}: {result['status']} "
                      f"after {result['subdivisions']} splits", file=sys.stderr, flush=True)
                return result

            low = at(lo)
            need(low["status"] == "attained", "inherited lower endpoint")
            high = ({"radius_ms": hi*step, "status": "excluded", "method": "inherited_independent_residual"}
                    if uniform_limit else at(hi))
            attained, excluded, probes = search_grid(at, lo, hi, low, high)
            status = ("right_censored" if high["status"] == "attained" else
                      "adjacent" if excluded and excluded["radius_ms"]-attained["radius_ms"] == step else "unresolved")
            rows.append({"cap_V": cap_volt, "shared_fraction": fraction, "status": status,
                         "last_attained": attained, "first_excluded": excluded, "probes": probes})
            print(f"{cap_volt} V, shared={fraction}: {attained['radius_ms']} {status} "
                  f"{excluded['radius_ms'] if excluded else ''}", file=sys.stderr, flush=True)
    return marker | {k: source[k] for k in ("count", "opening_allowance_mAh", "post_2c_samples", "tolerance_A", "reserve_W")} | {
        "terminal_target_W": target*source["count"], "nominal_cover_rectangles": len(cover.pairs),
        "nominal_cover_pieces": cover.start_pieces, "radius_step_ms": step, "fixed_pair_attained_ms": anchor,
        "fixed_pair_excluded_ms": independent_limit, "cases": rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(), "fresh retiming study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned retiming method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first, marker)
        claim(STUDY, build(*inputs, marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned retiming result")
    got = build(*inputs, marker, literal=args.action == "audit")
    need(emit(got) == STUDY.read_bytes(), "same retiming partition and witnesses")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256, "cases": len(got["cases"]),
                                    "adjacent_brackets": sum(row["status"] == "adjacent" for row in got["cases"]),
                                    "post_2c_samples": got["post_2c_samples"], "literal_cover_and_extrema": True}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
