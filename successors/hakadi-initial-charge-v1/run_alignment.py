"""Bound initial-charge sensitivity on the recorded Hakadi curves."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
sys.path.insert(0, str(HERE.with_name("hakadi-sodium-coupled-cutoff-v1")))
import run_cutoff as parent
from run_cutoff import arguments, claim, digest, encoded, load, prior, require

RECEIPT = OWNER / "docs/results/2026/11-28/hakadi-sodium-coupled-cutoff-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "run_alignment.py", "audit_alignment.py")
MODES = ("shared", "independent")


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned coupled-cutoff receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and all(digest(OWNER / name) == pin for name, pin in receipt["files_sha256"].items()),
            "unchanged inherited results and proof")
    cutoff, source, roles, _, method = parent.bind()
    inherited = parent.saved(parent.admission(method, plan["parent_method_sha256"]), plan["parent_study_sha256"])
    require(plan["resolution_uAh"] == 1 and plan["maximum_shift_uAh"] == max(plan["shift_allowances_mAh"]) * 1000,
            "registered integer-microampere-hour cutoff grid")
    freeze = {"study": plan["study"], "projection_sha256": digest(prior.DATA),
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, cutoff, source, roles, inherited, freeze


class Pair:
    def __init__(self, traces, cutoff, maximum):
        self.traces = traces
        self.start, self.end = cutoff["nominal_cutoff_ticks"]
        self.radius = cutoff["offset_radius_ticks"]
        self.lo = self.start - self.radius
        self.bits = cutoff["directed_inversion_bits"]
        self.indices, self.voltages = parent.contacts(traces, self.lo, self.end + self.radius, prior.SCALE // 10000)
        require(2 * min(v[0] for v in self.voltages) > max(v[1] for v in self.voltages),
                "all self and cross voltage derivative signs")
        self.prefix = [tuple(trace.prefix_at(i) for i in range(len(trace.points))) for trace in traces]
        require(min(p[max(0, ids[-1] - 1)][0] for p, ids in zip(self.prefix, self.indices, strict=True)) > maximum,
                "both shifted origins precede every earliest stop")

    def endpoint_cases(self, cutoff, mode):
        lo, hi = cutoff - self.radius, cutoff + self.radius
        if mode == "independent":
            return [(hi, lo)]
        return [(tick, tick) for tick in range(lo, hi + 1)]

    def evaluate(self, shift):
        initial_lo, initial_hi = self.traces[0].at_charge(shift, self.bits)
        first, second = self.indices

        @cache
        def work(branch, charge):
            return self.traces[branch].at_charge(charge, self.bits)

        def measure(a, b):
            i, j = max(0, first[a - self.lo] - 1), second[b - self.lo]
            q1, e1 = self.prefix[0][i]
            q2, e2 = self.prefix[1][j]
            loss = e1 - e2 - initial_hi, e1 - e2 - initial_lo
            if q1 - shift >= q2:
                lo, hi = work(0, q2 + shift)
                margin = e1 + e2 + initial_lo - 2 * hi, e1 + e2 + initial_hi - 2 * lo
            else:
                lo, hi = work(1, q1 - shift)
                margin = 2 * lo - e1 - e2 + initial_lo, 2 * hi - e1 - e2 + initial_hi
            return loss, margin

        return measure


def compact(start, states):
    bands = []
    for tick, state in enumerate(states[:-1], start):
        if bands and bands[-1][2:] == list(state):
            bands[-1][1] = tick + 1
        else:
            bands.append([tick, tick + 1, *state])
    return {"intervals": bands, "top_endpoint": list(states[-1]),
            "guaranteed_intervals": [sum(s[k] for s in states[:-1]) for k in (0, 1)]}


def positive(measure, a, b):
    return tuple(lo > 0 for lo, _ in measure(a, b))


def scan(pair, shift):
    measure = pair.evaluate(shift)
    count = [(0, 0)]
    for t in range(pair.lo, pair.end + pair.radius + 1):
        count.append(tuple(a + b for a, b in zip(count[-1], positive(measure, t, t), strict=True)))
    shared, independent = [], []
    for tick in range(pair.start, pair.end + 1):
        lo, hi = tick - pair.start, tick - pair.start + 2 * pair.radius + 1
        shared.append(tuple(b - a == hi - lo for a, b in zip(count[lo], count[hi], strict=True)))
        independent.append(positive(measure, tick + pair.radius, tick - pair.radius))
    return dict(zip(MODES, (shared, independent), strict=True))


def limit(pair, cutoff, mode, metric, maximum):
    cases = pair.endpoint_cases(cutoff, mode)

    def probe(tick):
        measure = pair.evaluate(Q(tick, 10**6))
        for a, b in cases:
            lo, hi = measure(a, b)[metric]
            if hi <= 0:
                return {"shift_uAh": tick, "effective_cutoffs_ticks": [a, b], "value_Wh": [lo, hi]}
            require(lo > 0, "directed arithmetic certifies the sign in each cutoff rectangle")
        return None

    initial = probe(0)
    if initial:
        return {"guarantee_through_uAh": None, "first_failure_witness": initial}
    failure = probe(maximum)
    if failure is None:
        return {"guarantee_through_uAh": maximum, "first_failure_witness": None}
    lo, hi = 0, maximum
    while hi - lo > 1:
        mid = (lo + hi) // 2
        witness = probe(mid)
        if witness is None:
            lo = mid
        else:
            hi, failure = mid, witness
    return {"guarantee_through_uAh": lo, "first_failure_witness": failure}


def compute(plan, cutoff, source, roles, inherited, marker):
    samples = prior.points(source, roles)
    unit = prior.SCALE
    traces = {(role["cell"], role["label_rate_C"]): prior.reconstruct([
        (t * (unit // 1000), v * (unit // 10000), i * (unit // 10000)) for t, v, i in samples[role["name"]]]) for role in roles}
    maximum = plan["maximum_shift_uAh"]
    cells = []
    both = {str(h): {} for h in plan["shift_allowances_mAh"]}
    for original in inherited["cells"]:
        cell = original["cell"]
        pair = Pair(tuple(traces[cell, rate] for rate in source["label_rates_C"]), cutoff, Q(maximum, 10**6))
        require(pair.voltages == original["prefix_voltage_ranges_ticks"], "same recorded voltage support")
        scans = {}
        for shift in plan["shift_allowances_mAh"]:
            key = str(shift)
            states = scan(pair, Q(shift, 1000))
            scans[key] = {mode: compact(pair.start, rows) for mode, rows in states.items()}
            for mode, rows in states.items():
                earlier = both[key].get(mode)
                both[key][mode] = rows if earlier is None else [tuple(a and b for a, b in zip(x, y, strict=True))
                                                              for x, y in zip(earlier, rows, strict=True)]
        checkpoints = {str(t): {mode: {name: limit(pair, t, mode, k, maximum)
                       for k, name in enumerate(plan["endpoint_metrics"])} for mode in MODES} for t in cutoff["checkpoints_ticks"]}
        cells.append({"cell": cell, "bands_by_allowance_mAh": scans, "checkpoints": checkpoints})
    tables = {h: {mode: compact(cutoff["nominal_cutoff_ticks"][0], series) for mode, series in modes.items()} for h, modes in both.items()}
    return marker | {"status": "PASS", "metrics": plan["endpoint_metrics"], "cells": cells, "joint_bands_by_allowance_mAh": tables}


def admit(freeze, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == freeze, "externally pinned initial-charge method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(digest(path) == pin and load(OUT / "first-attempt.json") == marker, "externally pinned initial-charge capture")
    return load(path)


if __name__ == "__main__":
    args = arguments()
    *inputs, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
    else:
        marker = admit(freeze, args.freeze_sha256)
        if args.action == "capture":
            OUT.mkdir()
            claim(OUT / "first-attempt.json", marker)
            claim(OUT / "study.json", compute(*inputs, marker))
        else:
            require(encoded(compute(*inputs, marker)) == encoded(recorded(marker, args.study_sha256)), "byte-identical initial-charge replay")
        print(digest(OUT / "study.json"))
