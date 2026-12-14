"""Freeze and replay the Hakadi series-window study."""

import argparse
from fractions import Fraction as Q
from functools import cache
from itertools import product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hakadi-sodium-voltage-window-v1")
RECEIPT = OWNER / "docs/results/2026/11-28/hakadi-sodium-voltage-window-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import study
from study import SCALE, claim, digest, encoded, load, require


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["source_receipt_sha256"]
    require(digest(RECEIPT) == pin, "pinned source verification")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and receipt["source_byte_and_extract_readback"]["all_bytes_and_samples_match"]
            and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()), "verified raw experiment")
    parent, roles, frozen = study.bind()
    require(load(PARENT / "freeze.json") == frozen
            and Q(parent["threshold_sensitivity_V"])*1000 == plan["cutoff_offset_halfwidth_mV"],
            "same verified source and threshold sensitivity")
    method = {"study": plan["study"], "source_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE / p) for p in ("README.md", "protocol.json", "run_series.py", "audit_series.py")}}
    return plan, parent, roles, method


def grids(plan):
    a, b, step = plan["cutoffs_mV"]
    radius = plan["cutoff_offset_halfwidth_mV"]
    require((b-a) % step == 0 and 0 < radius < a < b, "closed positive cutoff grid")
    return range(a, b+1, step), radius, Q(plan["maximum_initial_advance_mAh"], 1000)


def subtract(a, b):
    return a[0]-b[1], a[1]-b[0]


def add(a, b):
    return a[0]+b[0], a[1]+b[1]


def enclosure(work, tick):
    return [int(work[0]//tick), int(-(-work[1]//tick))]


def compute(plan, parent, roles, marker):
    measured = study.points(parent, roles)
    samples = {(r["label_rate_C"], r["cell"]): measured[r["name"]] for r in roles}
    grid, radius, shift = grids(plan)
    tick = Q(plan["work_quantum_Wh"])
    rates = {}
    for rate in plan["rate_labels_C"]:
        raw = [samples[rate, i] for i in (1, 2)]
        curves = [study.reconstruct([(t*(SCALE//1000), v*(SCALE//10000), i*(SCALE//10000))
                                    for t, v, i in xs]) for xs in raw]
        contacts = []
        work = []
        levels = sorted({c+d for c, d in product(grid, (-radius, 0, radius))})
        for curve in curves:
            row = {c: curve.stop(Q(c, 1000)*SCALE) for c in levels}
            require(all(x is not None and x[0] > shift for x in row.values()), "all contacts observed after every opening")
            contacts.append(row)
            work.append(cache(lambda target, tr=curve: tr.at_charge(target, plan["charge_inversion_bits"])))
        earliest = [t[levels[-1]][0] for t in contacts]
        gaps = [curve.local_voltage_range(0, shift)[0] - curve.local_voltage_range(other, curve.prefix_at(len(curve.points)-1)[0])[1]
                for curve, other in zip(curves, reversed(earliest), strict=True)]
        require(min(gaps) > 0, "positive derivative margin throughout the admitted advance")
        current = Q(min(i for xs in raw for _, _, i in xs), 10000)

        def operating_window(c, advance):
            details = [table[c] for table in contacts]
            remaining = [q-s for (q, _), s in zip(details, advance, strict=True)]
            stop = min(remaining)
            prefix = [f(s) if s else (Q(0), Q(0)) for f, s in zip(work, advance, strict=True)]
            delivered, stranded = (Q(0), Q(0)), (Q(0), Q(0))
            for f, s, (q, w), p in zip(work, advance, details, prefix, strict=True):
                last = (w, w) if s+stop == q else f(s+stop)
                delivered = add(delivered, subtract(last, p))
                stranded = add(stranded, subtract((w, w), last))
            return stop, delivered, stranded, [i+1 for i, x in enumerate(remaining) if x == stop]

        cases = []
        for c in grid:
            stop, nominal, loss, limiting = operating_window(c, (0, 0))
            low_left = operating_window(c+radius, (shift, 0))[1]
            low_right = operating_window(c+radius, (0, shift))[1]
            highest = operating_window(c-radius, (0, 0))[1]
            lowest = tuple(map(min, zip(low_left, low_right, strict=True)))
            worst = []
            for i, j in ((0, 1), (1, 0)):
                reached = contacts[i][c+radius][0]-shift
                q, w = contacts[j][c-radius]
                worst.append((Q(0), Q(0)) if q <= reached else subtract((w, w), work[j](reached)))
            cases.append({"cutoff_mV": c, "nominal_charge_Ah": stop, "nominal_cutoff_cells": limiting,
                          "nominal_work_nWh": enclosure(nominal, tick), "nominal_stranded_nWh": enclosure(loss, tick),
                          "minimum_work_nWh": enclosure(lowest, tick), "maximum_work_nWh": enclosure(highest, tick),
                          "maximum_stranded_nWh": enclosure(tuple(map(max, zip(*worst, strict=True))), tick),
                          "common_power_floor_W": 2*Q(c-radius, 1000)*current})
        rates[str(rate)] = {"reference_shared_current_A": current, "opening_minus_late_voltage_lower_V": gaps, "cases": cases}
    return marker | {"scope": plan["scope"], "rates": rates}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, parent, roles, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh series-window study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned series measurement and method")
    marker = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        require(load(first) == marker and digest(result) == args.study_sha256, "pinned first series result")
    if args.action == "audit":
        from audit_series import audit
        print(encoded(audit(plan, parent, roles, load(result), marker) | {"study_sha256": args.study_sha256}).decode(), end="")
        return
    output = compute(plan, parent, roles, marker)
    if args.action == "capture":
        claim(result, output)
    else:
        require(result.read_bytes() == encoded(output), "byte-identical series-window result")
    print(digest(result))


if __name__ == "__main__":
    main()
