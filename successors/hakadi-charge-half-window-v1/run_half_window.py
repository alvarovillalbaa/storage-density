"""Screen equal-charge Hakadi windows for agreement within both five-second halves."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import count, pairwise
from math import ceil
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("hakadi-charge-matched-mean-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-matched-mean-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_matched_mean as parent
from run_matched_mean import I_SCALE, MICRO, MeanMarks, Trace, allowed_starts, claim, digest, emit, need, phase, read
from audit_matched_mean import LiteralMeans, literal_starts, source_phase


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["matched_mean_receipt_sha256"]
    need(digest(RECEIPT) == pin and receipt["exact_replay"] and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "pinned matched-mean study")
    for path, expected in receipt["files_sha256_from_research_root"].items():
        src = ROOT / path
        need(src.is_relative_to(ROOT) and src.resolve() == src and digest(src) == expected, "confined pinned prior inputs")
    _, inputs, power_before, sizing, method = parent.bind()
    before = parent.OUT / "study.json"
    need(read(parent.FREEZE) == method and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(before) == receipt["study_sha256"] and read(parent.OUT / "first-attempt.json") == {
             "study": method["study"], "freeze_sha256": receipt["freeze_sha256"]}, "same archived matched-mean capture")
    freeze = {"study": plan["study"], "matched_mean_receipt_sha256": pin,
              "files_sha256": {name: digest(HERE / name) for name in ("README.md", "protocol.json", "run_half_window.py")}}
    return plan, inputs, sizing, read(before), freeze


class Half(NamedTuple):
    base: tuple
    low: Q
    high: Q


def value(model, t, span, literal):
    if literal:
        return Q(model.charge2(t+span)-model.charge2(t), 2*span*I_SCALE)
    start, _ = model.current_at(t)
    end, _ = model.current_at(t+span)
    return Q(end-start, 2*span*I_SCALE)


def half_range(model, a, b, literal):
    span = model.window//2
    x, y = value(model, a, span, literal), value(model, b, span, literal)
    ends = [x, y]
    if literal:
        middle = value(model, Q(a+b, 2), span, True)
        quadratic = 2*(x+y-2*middle)
        slope = y-x-quadratic
        if quadratic and 0 < (p := -slope/(2*quadratic)) < 1:
            ends.append(x+p*(slope+p*quadratic))
    else:
        slopes = []
        for t in (a, b):
            _, i0 = model.current_at(t)
            _, i1 = model.current_at(t+span)
            slopes.append(Q(i1-i0, span*I_SCALE))
        da, db = slopes
        if da*db < 0:
            ends.append(x+Q(b-a, 2)*da*(-da/(db-da)))
    return min(ends), max(ends)


def prepared(traces, cap, target, domains, literal):
    raw = {1: [], 2: []}
    for trace in traces:
        raw[trace.cell].extend(trace.eligible(cap, domains))
    high = {cell: max(p.upper for p in row) for cell, row in raw.items()}
    shifted = [[t-trace.model.window//2 for t in trace.model.times] for trace in traces]
    reduced = []
    for cell, rows in raw.items():
        for p in rows:
            if p.upper+high[3-cell] < target:
                continue
            trace = traces[p.trace]
            grid = shifted[p.trace]
            edges = [p.start, *grid[bisect_right(grid, p.start):bisect_left(grid, p.stop)], p.stop]
            for a, b in pairwise(edges):
                piece = p if a == p.start and b == p.stop else trace.piece(a, b)
                if piece.upper+high[3-cell] >= target:
                    reduced.append(Half(piece, *half_range(trace.model, a, b, literal)))
    return reduced


def eligible_pairs(pieces, target):
    active = {1: {}, 2: {}}
    expirations = []
    for i, a in enumerate(sorted(pieces, key=lambda x: x.base.min_amp)):
        current = a.base.min_amp
        cell = a.base.cell
        while expirations and expirations[0][0] < current:
            _, j, side = heappop(expirations)
            del active[side][j]
        for b in active[3-cell].values():
            if a.base.upper+b.base.upper >= target:
                yield (a, b) if cell == 1 else (b, a)
        active[cell][i] = a
        heappush(expirations, (a.base.max_amp, i, cell))


def distances(a, b):
    return max(0, a.low-b.high, b.low-a.high), max(abs(a.low-b.high), abs(b.low-a.high))


def share(a, b):
    return max(a.base.min_amp, b.base.min_amp), min(a.base.max_amp, b.base.max_amp)


def inverse(model, piece, current, at_start, at_end, iterations, literal):
    a, b = piece.start, piece.stop
    if current == at_start:
        return a, a
    if current == at_end:
        return b, b
    increasing = at_start < at_end
    for _ in range(iterations):
        x = Q(a+b, 2)
        mid = value(model, x, model.window, literal)
        if mid == current:
            return x, x
        if (mid < current) == increasing:
            a = x
        else:
            b = x
    return a, b


def descriptors(a, b):
    return [{"trace": p.trace, "start_piece_ms": [p.start, p.stop], "lower_power_W": Q(p.lower, MICRO)}
            for p in (a.base, b.base)]


def continuity(pair, traces, iterations, literal):
    models = [traces[p.base.trace].model for p in pair]
    span = [tuple(value(m, t, m.window, literal) for t in (p.base.start, p.base.stop))
            for p, m in zip(pair, models, strict=True)]
    for p, endpoints in zip(pair, span, strict=True):
        if endpoints[0] == endpoints[1] or sorted(endpoints) != [p.base.min_amp, p.base.max_amp]:
            return None
    low, high = share(*pair)
    if low > high:
        return None
    diffs = []
    for current in (low, high):
        ranges = [half_range(model, *inverse(model, p.base, current, *e, iterations, literal), literal)
                  for p, model, e in zip(pair, models, span, strict=True)]
        diffs.append([ranges[0][0]-ranges[1][1], ranges[0][1]-ranges[1][0]])
    for current, difference in zip((low, high), diffs, strict=True):
        if difference == [0, 0]:
            return {"mode": "endpoint_equality", "shared_current_A": current, "windows": descriptors(*pair)}
    if (diffs[0][1] < 0 < diffs[1][0]) or (diffs[1][1] < 0 < diffs[0][0]):
        return {"mode": "continuity", "shared_current_bracket_A": [low, high], "endpoint_half_differences_A": diffs,
                "windows": descriptors(*pair)}
    return None


def analyze(plan, traces, cap, target, domains, literal):
    parts = prepared(traces, cap, target, domains, literal)
    refine = cap == plan["refinement_voltage_ticks"]
    seq = count()
    queue, shortlist = [], []
    lower = upper = witness = None
    candidates = steps = 0

    def enter(a, b):
        nonlocal lower, upper, witness
        left, right = share(a, b)
        if left > right or a.base.upper+b.base.upper < target:
            return
        lo, hi = distances(a, b)
        lower = lo if lower is None else min(lower, lo)
        if a.base.lower+b.base.lower >= target:
            if upper is None or hi < upper:
                upper = hi
                witness = {"mode": "bounded_difference", "shared_current_A": left, "windows": descriptors(a, b)}
            if lo == 0:
                shortlist.append((hi, left-right, next(seq), a, b))
                shortlist.sort()
                del shortlist[plan["continuity_candidates"]:]
        if refine and (upper is None or lo < upper):
            heappush(queue, (lo, next(seq), a, b))

    for a, b in eligible_pairs(parts, target):
        candidates += 1
        enter(a, b)
    tol = Q(plan["mean_current_tolerance_A"])
    while queue and steps < plan["refinement_limit"] and (upper is None or upper-queue[0][0] > tol):
        _, _, a, b = heappop(queue)
        if (b.base.stop-b.base.start) > (a.base.stop-a.base.start):
            changing, fixed, swapped = b, a, True
        else:
            changing, fixed, swapped = a, b, False
        p = changing.base
        if p.stop == p.start:
            heappush(queue, (distances(a, b)[0], next(seq), a, b))
            break
        t = traces[p.trace]
        mid = Q(p.start+p.stop, 2)
        for left, right in ((p.start, mid), (mid, p.stop)):
            part = Half(t.piece(left, right), *half_range(t.model, left, right, literal))
            enter(fixed, part) if swapped else enter(part, fixed)
        steps += 1
    if refine:
        values = [q for q in (queue[0][0] if queue else None, upper) if q is not None]
        lower = min(values) if values else None
    if lower == 0:
        for _, _, _, a, b in shortlist:
            if exact := continuity((a, b), traces, plan["inverse_bisections"], literal):
                upper, witness = Q(0), exact
                break
    return {"power_relevant_start_pieces": len(parts), "candidate_pairs": candidates, "refinement_steps": steps,
            "minimum_half_current_difference_A": [lower, upper], "witness": witness}


def evaluate(plan, inputs, sizing, before, marker, literal=False):
    _, recharge, entries, _, older = inputs
    traces = []
    for i, entry in enumerate(entries):
        if literal:
            records = source_phase(entry, recharge["selection"])
            points = [(t, v, amp) for _, t, v, amp in records]
            bound = next(r for r in older["recharges"] if r["file"] == entry["name"])
            need([records[0][0], records[-1][0]] == bound["csv_rows_inclusive"] and len(records) == bound["samples"],
                 "same complete literal phase")
        else:
            points, _, _ = phase(entry, recharge)
        model = (LiteralMeans if literal else MeanMarks)(points, recharge["window_ms"], recharge["maximum_observed_gap_ms"])
        traces.append(Trace(i, entry["cell"], points, model))
    floor = Q(sizing["voltage_brackets"][str(plan["strings"])]["required_terminal_W_per_string"])
    need(recharge["window_ms"] == 10000 and all(before["curves"][str(cap)]["status"][str(plan["strings"])]
                                               == "matched_windows_reach_requirement" for cap in plan["voltage_checkpoints_ticks"]),
         "each cap reaches the same power floor with equal total charge")
    cases = {str(cap): analyze(plan, traces, cap, ceil(MICRO*floor), literal_starts if literal else allowed_starts, literal)
             for cap in plan["voltage_checkpoints_ticks"]}
    return marker | {"charge_window_ms": 10000, "half_ms": 5000, "required_terminal_W_per_string": floor,
                     "voltage_tick_V": before["voltage_tick_V"], "cases": cases,
                     "source_samples": sum(len(trace.points) for trace in traces)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh half-window study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned half-window method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, evaluate(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned half-window result")
    result = evaluate(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same half-window bounds and witnesses")
    if args.action == "replay":
        print(args.study_sha256)
    else:
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "voltage_settings_checked": len(result["cases"]),
                                      "source_samples_checked": result["source_samples"],
                                      "candidate_pairs_checked": sum(r["candidate_pairs"] for r in result["cases"].values()),
                                      "refinement_steps_checked": sum(r["refinement_steps"] for r in result["cases"].values())}))


if __name__ == "__main__":
    main()
