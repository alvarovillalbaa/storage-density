"""Enclose archived recharge power under a whole-window voltage ceiling."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import pairwise
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("hakadi-charge-power-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-power-verification.json"
SOLAR = ROOT / "solar-capture"
SOLAR_RECEIPT = SOLAR / "docs/results/2026/12-03/pv-hakadi-charge-threshold-verification.json"
SOLAR_RESULT = SOLAR / "successors/pv-hakadi-charge-threshold-v1/results/study.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_charge_ceiling.py", "audit_charge_ceiling.py")

sys.path.insert(0, str(PARENT))
import run_charge_power as parent
from run_charge_power import POWER_TICKS, claim, digest, emit, need, phase, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt, solar_receipt = read(RECEIPT), read(SOLAR_RECEIPT)
    need(digest(RECEIPT) == plan["recharge_receipt_sha256"]
         and digest(SOLAR_RECEIPT) == plan["taltech_threshold_receipt_sha256"], "pinned source and consumer receipts")
    for proof in (receipt, solar_receipt):
        need(proof["status"] == proof["independent_audit"]["status"] == "PASS" and proof["exact_replay"],
             "independently verified archived producer")
    sources = {str((OWNER / p).relative_to(ROOT)): h for p, h in receipt["files_sha256"].items()}
    sources.update({str(p.relative_to(ROOT)): h for p, h in (
        (RECEIPT, plan["recharge_receipt_sha256"]), (SOLAR_RECEIPT, plan["taltech_threshold_receipt_sha256"]),
        (SOLAR_RESULT, solar_receipt["study_sha256"]))})
    for name, pin in sources.items():
        src = ROOT / name
        need(src.is_relative_to(ROOT) and src.resolve() == src and digest(src) == pin, "confined pinned input")
    recharge_plan, entries, frozen = parent.bind()
    before = PARENT / "results/study.json"
    need(read(parent.FREEZE) == frozen and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(before) == receipt["study_sha256"] and recharge_plan["window_ms"] == 10_000
         and Q(plan["voltage_tick_V"]) == Q(1, 10000), "same source recharge boundaries")
    dispatch = read(SOLAR_RESULT)
    need(dispatch["candidate_is_exact"] and solar_receipt["independent_audit"]["exact_charge_threshold"],
         "same independently verified TalTech terminal requirement")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in FILES}}
    return plan, recharge_plan, entries, dispatch, read(before), freeze


class Rolling:
    """Exact power primitives and slopes from linear voltage and current."""

    def __init__(self, points, window, max_gap):
        self.times = [x[0] for x in points]
        self.window = window
        self.data = []
        self.prefix = [0]
        for (t, v, i), (u, w, j) in pairwise(points):
            dt = u - t
            need(0 < dt <= max_gap, "strict native timing")
            a, b, c = v*i, v*(j-i)+i*(w-v), (w-v)*(j-i)
            self.data.append((dt, a, b, c))
            self.prefix.append(self.prefix[-1] + dt * (6*a + 3*b + 2*c))
        self.last_power = points[-1][1] * points[-1][2]

    def at(self, t):
        j = bisect_right(self.times, t) - 1
        if j == len(self.data):
            need(t == self.times[-1], "complete observed phase")
            return self.prefix[-1], self.last_power
        d, a, b, c = self.data[j]
        h = t - self.times[j]
        if not h:
            return self.prefix[j], a
        scaled = Q(h) / d
        return (self.prefix[j] + h * (6*a + scaled*(3*b + 2*c*scaled)),
                a + scaled*(b + c*scaled))

    def mark(self, start):
        a, pa = self.at(start)
        b, pb = self.at(start + self.window)
        return Q(b-a, 6*self.window*POWER_TICKS), Q(pb-pa, self.window*POWER_TICKS)

    def bound(self, a, b, left, right):
        fa, da = left
        fb, db = right
        h = Q(b-a, 3)
        return max(fa, fb, fa+h*da, fb-h*db)


def allowed_starts(points, voltage, window):
    spans = []
    for (a, v, _), (b, w, _) in pairwise(points):
        if min(v, w) > voltage:
            continue
        left, right = a, b
        if max(v, w) > voltage:
            crossing = a + Q((voltage-v)*(b-a), w-v)
            if v > voltage:
                left = crossing
            else:
                right = crossing
        if spans and spans[-1][1] == left:
            spans[-1] = spans[-1][0], right
        else:
            spans.append((left, right))
    return [(lo, hi-window) for lo, hi in spans if hi-lo >= window]


def combine(parts):
    if not parts:
        return None
    witness = max((lo, -t) for lo, _, t in parts)
    return witness[0], max(hi for _, hi, _ in parts), -witness[1]


class Envelope:
    def __init__(self, model, block_size):
        self.model = model
        self.block_size = block_size
        native = model.times
        first, final = native[0], native[-1] - model.window
        self.grid = sorted({t for t in native if t <= final} | {t-model.window for t in native if t-model.window >= first})
        need(self.grid and self.grid[0] == first and self.grid[-1] == final and final > first, "complete rolling-start support")
        self.nodes = [model.mark(t) for t in self.grid]
        self.atoms = [self.piece(a, b, left, right) for (a, b), (left, right) in
                      zip(pairwise(self.grid), pairwise(self.nodes), strict=True)]
        self.blocks = [combine(self.atoms[i:i+block_size]) for i in range(0, len(self.atoms), block_size)]

    def piece(self, a, b, left=None, right=None):
        if left is None:
            left = self.model.mark(a)
        if right is None:
            right = self.model.mark(b)
        lower, at = (left[0], a) if left[0] >= right[0] else (right[0], b)
        return lower, self.model.bound(a, b, left, right), at

    def range_bound(self, left, right):
        i, j = bisect_left(self.grid, left), bisect_right(self.grid, right) - 1
        if i >= j:
            if i == j and left < self.grid[i] < right:
                return combine([self.piece(left, self.grid[i], right=self.nodes[i]),
                                self.piece(self.grid[i], right, left=self.nodes[i])])
            return self.piece(left, right)
        parts = []
        if left < self.grid[i]:
            parts.append(self.piece(left, self.grid[i], right=self.nodes[i]))
        if self.grid[j] < right:
            parts.append(self.piece(self.grid[j], right, left=self.nodes[j]))
        width = self.block_size
        full_start, full_end = (i+width-1)//width, j//width
        if full_start >= full_end:
            parts.extend(self.atoms[i:j])
        else:
            parts.extend(self.atoms[i:full_start*width])
            parts.extend(self.blocks[full_start:full_end])
            parts.extend(self.atoms[full_end*width:j])
        return combine(parts)

    def at(self, starts):
        return combine([self.range_bound(a, b) for a, b in starts])


def classify(enclosure, required):
    if enclosure is None:
        return "missing_window"
    lo, hi = enclosure
    if hi < required:
        return "excluded"
    if lo >= required:
        return "independent_windows_reach_requirement"
    return "straddles"


def comparison(plan, entries, dispatch, before, traces, marker, domains):
    threshold = Q(dispatch["per_string_required_terminal_W"])
    need(threshold > 0 and dispatch["strings"] == 79, "same 79-string dispatch target")
    all_cards = {}

    def at(voltage):
        if voltage in all_cards:
            return all_cards[voltage]
        rows = []
        powers = {1: [], 2: []}
        for entry, (points, envelope) in zip(entries, traces, strict=True):
            starts = domains(points, voltage, envelope.model.window)
            bound = envelope.at(starts)
            if bound is not None:
                powers[entry["cell"]].append(bound)
            rows.append({"file": entry["name"], "starts_components": len(starts), "power_enclosure_W": bound[:2] if bound else None,
                         "attaining_window_start_ms": bound[2] if bound else None})
        pair = tuple(sum(max(r[i] for r in rows) for rows in powers.values()) for i in range(2)) if all(powers.values()) else None
        status = classify(pair, threshold)
        card = {"voltage_ticks": voltage, "traces": rows, "pair_power_enclosure_W": pair,
                "status": status, "minimum_modeled_strings": ceil(threshold * dispatch["strings"] / pair[1])
                if pair and pair[1] > 0 else None}
        all_cards[voltage] = card
        return card

    for voltage in plan["voltage_checkpoints_ticks"]:
        at(voltage)

    def bracket():
        fail = [v for v, c in all_cards.items() if c["status"] in ("missing_window", "excluded")]
        admit = [v for v, c in all_cards.items() if c["status"] == "independent_windows_reach_requirement"]
        return (max(fail) if fail else None, min(admit) if admit else None)

    low, high = bracket()
    while low is not None and high is not None and high-low > 1:
        mid = (low+high)//2
        if at(mid)["status"] == "straddles":
            for other in (mid-1, mid+1):
                if low < other < high:
                    at(other)
        update = bracket()
        if update == (low, high):
            break
        low, high = update
    need(low is None or high is None or low < high, "consistent monotone bracket of true maxima")
    outer = Q(before["asynchronous_series_pair_upper"]["ten_second_terminal_upper_W"])
    need(all(c["pair_power_enclosure_W"] is None or c["pair_power_enclosure_W"][0] <= outer for c in all_cards.values()),
         "voltage-limited witnesses lie within the earlier unrestricted upper envelope")
    return marker | {"charge_window_ms": 10000, "voltage_tick_V": plan["voltage_tick_V"], "modeled_strings": dispatch["strings"],
                     "required_terminal_W_per_string": threshold, "last_excluded_voltage_ticks": low, "first_admitted_voltage_ticks": high,
                     "rolling_cubic_pieces": [len(e.atoms) for _, e in traces],
                     "curves": {str(v): all_cards[v] for v in sorted(all_cards)}}


def evaluate(plan, recharge_plan, entries, dispatch, before, marker):
    traces = []
    for entry in entries:
        points, _, _ = phase(entry, recharge_plan)
        rolling = Rolling(points, recharge_plan["window_ms"], recharge_plan["maximum_observed_gap_ms"])
        traces.append((points, Envelope(rolling, plan["block_size"])))
    return comparison(plan, entries, dispatch, before, traces, marker, allowed_starts)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh voltage-conditioned recharge study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned voltage-conditioned method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        value = evaluate(*inputs, marker)
        claim(study, value)
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned voltage-conditioned result")
    if args.action == "replay":
        need(study.read_bytes() == emit(evaluate(*inputs, marker)), "exact recharge ceiling replay")
        print(args.study_sha256)
    else:
        from audit_charge_ceiling import audit
        sys.stdout.buffer.write(emit(audit(*inputs, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
