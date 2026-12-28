"""Bracket the supported shared-clock radius for the archived Hakadi pair."""

import argparse
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-jitter-transition-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-jitter-transition-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0, str(PREVIOUS))
import run_jitter_transition as previous
from run_jitter_allowance import RollingVoltage, claim, controls, digest, emit, literal_max_voltage, need, read, reconstruct
from run_rolling_gap import value


def bind():
    plan = read(HERE / "protocol.json")
    proof = read(RECEIPT)
    pin = plan["independent_timing_verification_sha256"]
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"]
         and proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified independent frontier")
    sources = proof["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    solar = {
        "solar-capture/docs/results/2026/12-03/pv-hakadi-charge-threshold-verification.json",
        "solar-capture/successors/pv-hakadi-charge-threshold-v1/results/study.json",
    }
    for path, want in sources.items():
        src = ROOT / path
        need(src.resolve() == src and (src.is_relative_to(OWNER) or path in solar)
             and digest(src) == want, "confined pinned sources")
    _, inputs, origin, _, frozen = previous.bind()
    need(read(previous.FREEZE) == frozen and digest(previous.FREEZE) == proof["freeze_sha256"]
         and digest(previous.STUDY) == proof["study_sha256"], "same frozen independent frontier")
    source = read(previous.STUDY)
    need(plan["opening_allowance_mAh"] == source["allowance_corners_mAh"][0]
         and plan["power_role"] == "dispatch_with_reserve" and source["grid_maximum_closed_throughout"],
         "inherited tight corner and closed independent bracket")
    files = ("README.md", "protocol.json", "run_shared_clock.py")
    freeze = {"study": plan["study"], "source_sha256": sources, "files_sha256": {n: digest(HERE/n) for n in files}}
    return plan, inputs, origin, source, freeze


@dataclass(frozen=True)
class Quadratic:
    curvature: Q
    slope: Q
    intercept: Q

    def at(self, x):
        return (self.curvature*x+self.slope)*x+self.intercept

    def derivative(self, x):
        return 2*self.curvature*x+self.slope


def pieces(times, start, radius, shifts, sample):
    knots = {-radius, radius}
    for shift in shifts:
        anchor = start+shift
        inner = times[bisect_right(times, anchor-radius):bisect_left(times, anchor+radius)]
        knots.update(t-anchor for t in inner)
    edges = sorted(knots)
    for a, b in pairwise(edges if radius else edges*2):
        first, mid, last = sample(start+a), sample(start+(a+b)/2), sample(start+b)
        if a == b:
            yield a, b, Quadratic(Q(0), Q(0), first)
            continue
        curvature = 2*(first+last-2*mid)/(b-a)**2
        slope = (last-first)/(b-a)-curvature*(a+b)
        yield a, b, Quadratic(curvature, slope, first-a*(curvature*a+slope))


def edges_in_strip(a, b, c, d, width):
    """Clip the four box edges and include the two strip boundaries."""
    for x in {a, b}:
        lo, hi = max(c, x-width), min(d, x+width)
        if lo <= hi:
            yield (x, lo), (x, hi)
    for y in {c, d}:
        lo, hi = max(a, y-width), min(b, y+width)
        if lo <= hi:
            yield (lo, y), (hi, y)
    for shift in {-width, width}:
        lo, hi = max(a, c+shift), min(b, d+shift)
        if lo <= hi:
            yield (lo, lo-shift), (hi, hi-shift)


def literal_edges(a, b, c, d, width):
    limits = ((-1, 0, -a), (1, 0, b), (0, -1, -c), (0, 1, d), (1, -1, width), (-1, 1, width))
    vertices = set()
    for (p, q, r), (x, y, z) in combinations(limits, 2):
        determinant = p*y-x*q
        if determinant:
            u, v = (r*y-q*z)/determinant, (p*z-r*x)/determinant
            if all(l*u+m*v <= n for l, m, n in limits):
                vertices.add((u, v))
    for l, m, n in limits:
        on_edge = sorted((u, v) for u, v in vertices if l*u+m*v == n)
        if on_edge:
            yield on_edge[0], on_edge[-1]


def extrema(first, second, width, literal):
    outer = literal_edges if literal else edges_in_strip
    low, high = None, None
    for (a, b, f), (c, d, g) in product(first, second):
        if a-d > width or c-b > width:
            continue
        candidates = set()
        for (u, v), (end_u, end_v) in outer(a, b, c, d, width):
            candidates.update(((u, v), (end_u, end_v)))
            du, dv = end_u-u, end_v-v
            tangent = f.derivative(u)*du-g.derivative(v)*dv
            curvature = f.curvature*du**2-g.curvature*dv**2
            if curvature:
                w = -tangent/(2*curvature)
                if 0 < w < 1:
                    candidates.add((u+w*du, v+w*dv))
        if f.curvature and g.curvature:
            u, v = -f.slope/(2*f.curvature), -g.slope/(2*g.curvature)
            if a <= u <= b and c <= v <= d and abs(u-v) <= width:
                candidates.add((u, v))
        for u, v in candidates:
            point = (f.at(u)-g.at(v), u, v)
            low = point if low is None else min(low, point)
            high = point if high is None else max(high, point)
    need(low is not None, "nonempty timing set")
    return low, high


def bracket(probe, cap, fraction, step, limit):
    start, end = probe(Q(0), fraction, cap), probe(limit*step, fraction, cap)
    need(start["status"] == "attained", "inherited nominal witness")
    if end["status"] == "attained":
        return {"attained": end, "excluded": None, "status": "right_censored"}
    # Seek the last certified lower endpoint and first actual failure separately.
    # Power bounds can leave an interval between them.
    def boundary(status):
        a, b = 0, limit
        while b-a > 1:
            m = (a+b)//2
            if probe(m*step, fraction, cap)["status"] == status:
                if status == "attained":
                    a = m
                else:
                    b = m
            elif status == "attained":
                b = m
            else:
                a = m
        return a if status == "attained" else b

    a = boundary("attained")
    b = boundary("excluded") if end["status"] == "excluded" else None
    return {"attained": probe(a*step, fraction, cap), "excluded": probe(b*step, fraction, cap) if b else None,
            "status": "adjacent" if b == a+1 else "unresolved"}


def build(plan, inputs, origin, source, marker, literal=False):
    traces, coordinates, tolerance = reconstruct(inputs, origin, literal)
    count = source["count"]
    windows = source["last_attained_throughout"]["reserve"]["witness"]["windows"]
    starts = [Q(w["nominal_start_ms"]) for w in windows]
    window, quarter = source["charge_window_ms"], source["quarter_ms"]
    target = Q(source["base_pack_terminal_requirement_W"])+Q(source["reserve_W"])
    allowance = Q(plan["opening_allowance_mAh"], 1000)
    tick = Q(source["voltage_tick_V"])
    bias = Q(source["current_bias_bound_A"])
    rolling = [RollingVoltage(t, literal) for t in traces]
    caps = list(map(Q, source["certified_cap_interval_ticks"]))
    fractions = list(map(Q, plan["shared_fractions"]))
    step = Q(plan["radius_step_ms"])
    limit = plan["radius_limit_ms"]/step
    need(window == 4*quarter and limit.denominator == 1, "registered grid and quarters")
    need(all(t.model.times[0] <= s-limit*step <= s+limit*step+window <= t.model.times[-1]
             for t, s in zip(traces, starts, strict=True)), "whole search interval supported")

    @cache
    def marginal(radius):
        peak, power = [], []
        for trace, start, voltage in zip(traces, starts, rolling, strict=True):
            a, b = start-radius, start+radius
            if literal:
                peak.append(literal_max_voltage(trace.points, a, b+window)+1)
            else:
                peak.append(max(voltage.at(a), voltage.at(b+window), voltage.interior_peak(a, b+window))+1)
            grid = (a, *trace.grid[bisect_right(trace.grid, a):bisect_left(trace.grid, b)], b)
            power.append(min(min(controls(trace.model.power, l, r, literal)) for l, r in pairwise(grid)))
        # Equal shifts are feasible for every common fraction.
        upper = min(sum(t.model.power.mark(s+shift)[0] for t, s in zip(traces, starts, strict=True))
                    for shift in (-radius, Q(0), radius))
        return max(peak)*tick, count*sum(power), count*upper

    @cache
    def timing(radius, fraction):
        width = 2*radius*(1-fraction)
        current = []
        for k in range(4):
            offset = k*quarter
            means = [tuple(pieces(t.model.times, s, radius, (offset, offset+quarter),
                                  lambda x: value(t.model, x+offset, quarter, literal)))
                     for t,s in zip(traces, starts, strict=True)]
            current.append(extrema(*means, width, literal))
        amp, index, u, v = max((abs(gap), k, u, v) for k, ends in enumerate(current) for gap, u, v in ends)
        coords = [[tuple(pieces(t.model.times, s, radius, (0,), lambda x: charge.admissible(x, x)[j]))
                   for j in (0, 1)] for t, s, charge in zip(traces, starts, coordinates, strict=True)]
        low_at = extrema(coords[0][1], coords[1][0], width, literal)[0]
        high_at = extrema(coords[0][0], coords[1][1], width, literal)[1]
        lo, hi = -low_at[0], -high_at[0]
        need(abs(value(traces[0].model, starts[0]+u+index*quarter, quarter, literal)
                 -value(traces[1].model, starts[1]+v+index*quarter, quarter, literal)) == amp, "exact current witness")
        for (gap, x, y), i, j in ((low_at, 1, 0), (high_at, 0, 1)):
            need(coordinates[0].admissible(starts[0]+x, starts[0]+x)[i]
                 -coordinates[1].admissible(starts[1]+y, starts[1]+y)[j] == gap, "exact charge witness")
        return amp, index, [u, v], lo, hi

    @cache
    def probe(radius, fraction, cap):
        amp, index, shifts, lo, hi = timing(radius, fraction)
        low, high = max(lo, -allowance), min(hi, allowance)
        correction = min(max(Q(0), low), high) if low <= high else None
        voltage, power_lo, power_hi = marginal(radius)
        failures = [name for name, check in (
            ("quarter_current", amp > tolerance), ("voltage", voltage > cap*tick),
            ("opening_charge", correction is None), ("terminal_power", power_hi < target),
        ) if check]
        status = "excluded" if failures else "attained" if power_lo >= target else "unresolved"
        return {"radius_ms": radius, "status": status, "failures": failures,
                "worst_quarter_gap_A_with_bias": amp+2*bias, "worst_quarter": index+1, "worst_gap_shifts_ms": shifts,
                "worst_voltage_V_with_bias": voltage, "terminal_power_enclosure_W": [power_lo, power_hi],
                "correction_interval_Ah": [lo, hi], "signed_opening_offset_Ah": correction}

    good = Q(source["last_attained_throughout"]["radius_ms"])
    bad = Q(source["first_excluded_throughout"]["radius_ms"])
    anchors = [probe(good, Q(0), caps[0]), probe(bad, Q(0), caps[1])]
    need(anchors[0]["status"] == "attained" and anchors[1]["status"] == "excluded", "independent endpoints reproduced")
    cases = []
    for cap, fraction in product(caps, fractions):
        row = bracket(probe, cap, fraction, step, int(limit))
        bound = bad/(1-fraction) if fraction < 1 else None
        need(bound is None or row["attained"]["radius_ms"] < bound, "inherited any-start exclusion")
        cases.append({"shared_fraction": fraction, "cap_V": cap*tick, "any_start_first_excluded_at_or_above_ms": bound, **row})
    common = ("count", "charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A",
              "voltage_bias_bound_V", "tolerance_A", "base_pack_terminal_requirement_W", "reserve_W",
              "post_2c_samples", "preceding_discharge_label_C")
    return marker | {k: source[k] for k in common} | {"nominal_starts_ms": starts,
        "opening_allowance_mAh": plan["opening_allowance_mAh"], "radius_step_ms": step, "radius_limit_ms": limit*step,
        "independent_anchors": anchors, "cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(), "fresh shared-clock study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned shared-clock method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first, marker)
        claim(STUDY, build(*inputs, marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned shared-clock result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == STUDY.read_bytes(), "same independent extrema and certificates")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                    "post_2c_samples": result["post_2c_samples"], "cases": len(result["cases"]),
                                    "adjacent_brackets": sum(row["status"] == "adjacent" for row in result["cases"]),
                                    "literal_bounding_line_intersections": True}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
