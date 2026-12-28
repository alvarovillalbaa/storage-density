"""Screen Hakadi voltage-conditioned power with exact equal mean charge current."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import pairwise
from math import ceil, floor
from pathlib import Path
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("hakadi-charge-voltage-sizing-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-voltage-sizing-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_matched_mean.py", "audit_matched_mean.py")
MICRO = 1_000_000
I_SCALE = 10_000

sys.path.insert(0, str(PARENT))
import run_charge_sizing as sizing
from run_charge_sizing import Rolling, allowed_starts, claim, digest, emit, need, phase, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["voltage_sizing_receipt_sha256"]
    need(digest(RECEIPT) == pin and receipt["exact_replay"] and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "pinned independently verified sizing")
    for path, expected in receipt["files_sha256_from_research_root"].items():
        src = ROOT / path
        need(src.is_relative_to(ROOT) and src.resolve() == src and digest(src) == expected, "confined pinned input")
    _, inputs, power_before, method = sizing.bind()
    before = sizing.OUT / "study.json"
    need(read(sizing.FREEZE) == method and digest(sizing.FREEZE) == receipt["freeze_sha256"]
         and digest(before) == receipt["study_sha256"] and read(sizing.OUT / "first-attempt.json") == {
             "study": method["study"], "freeze_sha256": receipt["freeze_sha256"]}, "same archived sizing first capture")
    freeze = {"study": plan["study"], "voltage_sizing_receipt_sha256": pin,
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, inputs, power_before, read(before), freeze


class Piece(NamedTuple):
    trace: int
    cell: int
    start: Q
    stop: Q
    min_amp: Q
    max_amp: Q
    lower: int
    upper: int


class MeanMarks:
    """Rolling power and mean-current values and first derivatives."""

    def __init__(self, points, window, max_gap):
        self.power = Rolling(points, window, max_gap)
        self.times = self.power.times
        self.window = window
        self.amps = [v[2] for v in points]
        self.prefix = [0]
        for (t, u), (a, b) in zip(pairwise(self.times), pairwise(self.amps), strict=True):
            self.prefix.append(self.prefix[-1] + (u-t)*(a+b))

    def current_at(self, t):
        j = bisect_right(self.times, t)-1
        h = t-self.times[j]
        if not h:
            return self.prefix[j], self.amps[j]
        slope = Q(self.amps[j+1]-self.amps[j], self.times[j+1]-self.times[j])
        a = self.amps[j]
        return self.prefix[j] + h*(2*a+h*slope), a+h*slope

    def mark(self, t):
        fa, ia = self.current_at(t)
        fb, ib = self.current_at(t+self.window)
        return (*self.power.mark(t), Q(fb-fa, 2*self.window*I_SCALE), Q(ib-ia, self.window*I_SCALE))

    def bounds(self, a, b, left, right):
        p0, dp0, i0, di0 = left
        p1, dp1, i1, di1 = right
        h = b-a
        controls = (p0, p0+h*dp0/3, p1-h*dp1/3, p1)
        current = [i0, i1]
        if di0*di1 < 0:
            pivot = -di0/(di1-di0)
            current.append(i0+h*pivot*di0/2)
        return min(current), max(current), floor(MICRO*min(controls)), ceil(MICRO*max(controls))


class Trace:
    def __init__(self, index, cell, points, model):
        self.index = index
        self.cell = cell
        self.points = points
        self.model = model
        first, final = model.times[0], model.times[-1]-model.window
        self.grid = sorted({t for t in model.times if t <= final} | {t-model.window for t in model.times if t-model.window >= first})
        need(self.grid and self.grid[0] == first and self.grid[-1] == final and final > first, "complete window-start domain")
        marks = [model.mark(t) for t in self.grid]
        self.pieces = [self.piece(a, b, left, right) for (a, b), (left, right) in
                       zip(pairwise(self.grid), pairwise(marks), strict=True)]

    def piece(self, a, b, left=None, right=None):
        if left is None:
            left = self.model.mark(a)
        if right is None:
            right = self.model.mark(b)
        return Piece(self.index, self.cell, a, b, *self.model.bounds(a, b, left, right))

    def eligible(self, cap, domains):
        for a, b in domains(self.points, cap, self.model.window):
            i = bisect_left(self.grid, a)
            j = bisect_right(self.grid, b)-1
            if i > j or a == b:
                yield self.piece(a, b)
            else:
                if a < self.grid[i]:
                    yield self.piece(a, self.grid[i])
                yield from self.pieces[i:j]
                if self.grid[j] < b:
                    yield self.piece(self.grid[j], b)


def match(pieces, reverse=False):
    """Maximize each bound over overlapping exact current ranges."""
    data = sorted(pieces, key=(lambda p: -p.max_amp) if reverse else (lambda p: p.min_amp))
    heap = {1: [[], []], 2: [[], []]}
    best = [None, None]
    for i, p in enumerate(data):
        at = p.max_amp if reverse else p.min_amp
        for slot, power in enumerate((p.lower, p.upper)):
            other = heap[3-p.cell][slot]
            while other:
                q = data[other[0][1]]
                if (q.min_amp > at if reverse else q.max_amp < at):
                    heappop(other)
                else:
                    break
            if other:
                total = power-other[0][0]
                if best[slot] is None or total > best[slot][0]:
                    best[slot] = total, at, p, q
            heappush(heap[p.cell][slot], (-power, i))
    return best


def setting(traces, cap, domains, reverse):
    pieces = [p for trace in traces for p in trace.eligible(cap, domains)]
    best = match(pieces, reverse)
    if best[0] is None:
        need(best[1] is None, "both score sweeps cover the same matches")
        return {"eligible_pieces": len(pieces), "matched_power_enclosure_W": None, "lower_witness": None}
    bounds = [Q(row[0], MICRO) for row in best]
    _, at, a, b = best[0]
    return {"eligible_pieces": len(pieces), "matched_power_enclosure_W": bounds,
            "lower_witness": {"mean_current_A": at, "windows": [
                {"trace_index": p.trace, "start_piece_ms": [p.start, p.stop], "lower_power_W": Q(p.lower, MICRO)}
                for p in sorted((a, b), key=lambda x: x.cell)]}}


def results(plan, traces, power_before, sizing_before, marker, domains, reverse=False):
    caps = {}
    need(Q(plan["power_tick_W"]) == Q(1, MICRO), "registered outward power grid")
    required = {n: Q(sizing_before["voltage_brackets"][str(n)]["required_terminal_W_per_string"]) for n in (80, 81, 82)}

    def at(cap):
        if cap not in caps:
            card = setting(traces, cap, domains, reverse)
            bounds = card["matched_power_enclosure_W"]
            original = sizing_before["probes"].get(str(cap)) or power_before["curves"].get(str(cap))
            if original and bounds:
                prior = list(map(Q, original["pair_power_enclosure_W"]))
                need(bounds[0] <= prior[1] and bounds[1] <= prior[1] + Q(2, MICRO), "overlap screen is within independent windows")
            card["status"] = {str(n): ("no_common_charge" if bounds is None else "excluded" if bounds[1] < value
                                     else "matched_windows_reach_requirement" if bounds[0] >= value else "straddles")
                              for n, value in required.items()}
            card["minimum_modeled_strings"] = ceil(80*required[80]/bounds[1]) if bounds and bounds[1] > 0 else None
            caps[cap] = card
        return caps[cap]

    for c in plan["voltage_checkpoints_ticks"]:
        at(c)
    failed = [c for c, card in caps.items() if card["status"]["80"] in ("excluded", "no_common_charge")]
    reached = [c for c, card in caps.items() if card["status"]["80"] == "matched_windows_reach_requirement"]
    low, high = max(failed, default=None), min(reached, default=None)
    for _ in range(10):
        if low is None or high is None or high-low <= 1:
            break
        mid = (low+high)//2
        status = at(mid)["status"]["80"]
        if status in ("excluded", "no_common_charge"):
            low = mid
        elif status == "matched_windows_reach_requirement":
            high = mid
        else:
            break
    need(low is None or high is None or low < high, "consistent monotone bracket")
    return marker | {"charge_window_ms": 10000, "voltage_tick_V": power_before["voltage_tick_V"],
                     "current_match": "exact_ten_second_mean", "voltage_bracket_strings": 80,
                     "last_excluded_voltage_ticks": low, "first_admitted_voltage_ticks": high,
                     "rolling_pieces": [len(trace.pieces) for trace in traces],
                     "curves": {str(v): caps[v] for v in sorted(caps)}}


def evaluate(plan, inputs, power_before, sizing_before, marker):
    _, recharge, entries, _, _ = inputs
    traces = []
    for i, entry in enumerate(entries):
        points, _, _ = phase(entry, recharge)
        traces.append(Trace(i, entry["cell"], points, MeanMarks(points, recharge["window_ms"], recharge["maximum_observed_gap_ms"])))
    return results(plan, traces, power_before, sizing_before, marker, allowed_starts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh mean-current match study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned mean-current method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, evaluate(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned mean-current result")
    if args.action == "replay":
        need(study.read_bytes() == emit(evaluate(*inputs, marker)), "exact mean-current replay")
        print(args.study_sha256)
    else:
        from audit_matched_mean import audit
        sys.stdout.buffer.write(emit(audit(*inputs, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
