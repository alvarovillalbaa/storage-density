"""Certify whether an affine entropy curvature can fit both dome coordinates."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
BUILD = HERE.with_name("lfp-excess-entropy-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-excess-entropy-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(BUILD))
import run_entropy as previous
from study import Interval as I, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["excess_entropy_receipt_sha256"]
    receipt = read(RECEIPT)
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified correction construction")
    paths = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in paths.items():
        src = OWNER / path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want, "confined exact input")
    parent, ref, t0, fits, baseline, old_freeze = previous.bind()
    need(read(previous.FREEZE) == old_freeze and digest(previous.FREEZE) == receipt["freeze_sha256"]
         and digest(previous.RESULT) == receipt["study_sha256"], "same frozen correction construction")
    method = {"study": plan["study"], "source_sha256": paths, "files_sha256": {
        name: digest(HERE / name) for name in ("README.md", "protocol.json", "run_shape.py", "audit_shape.py")}}
    return plan, parent["source"], ref, t0, fits, baseline, method


def margin_for_cell(poly, derivative, y, requirement, t0, delta, right_delta, lo, hi):
    x = I(lo, hi)
    p = x*(I(1)-x)
    value = I(t0/delta)*previous.prior.enclosure(poly, lo, hi)-I(1)
    slope = I(t0/delta)*previous.prior.enclosure(derivative, lo, hi)
    at_x = value/p
    b = (slope*p-value*(I(1)-I(2)*x))/(p*p)
    w = I(1)+I(y*(1-y))*(at_x+b*(I(y)-x))
    return I(right_delta)*w-requirement


def build(plan, source, ref, t0, fits, baseline, marker):
    lo, hi = map(Q, source["apex_composition"]["left"])
    deltas = [Q(t)-ref for t in source["apex_temperature_C"]["left"]]
    right_delta = Q(source["apex_temperature_C"]["right"][1])-ref
    n = plan["li_poor_apex_cells"]
    step = (hi-lo)/n
    results = {}
    for name, fit in fits.items():
        p = previous.prior.cooling_polynomial(fit["coefficients"])
        p[0] -= I(1)
        d = previous.prior.derivative(p)
        witness = sum(map(Q, baseline["fits"][name]["gaps"]["right"]["maximum_x"]))/2
        a, b, c, e = fit["contacts"]
        need(a[1] < lo < hi < b[0] < c[1] < witness < e[0] and 0 < min(deltas) and right_delta > 0,
             "interior target and witness in disjoint original gaps")
        needed = I(t0)*previous.prior.enclosure(p, witness, witness)
        records = []
        for i in range(n):
            low, high = lo+i*step, lo+(i+1)*step
            margins = [margin_for_cell(p, d, witness, needed, t0, delta, right_delta, low, high).bounds() for delta in deltas]
            records.append({"x": [low, high], "margins_K": margins})
        upper = max(v[1] for row in records for v in row["margins_K"])
        results[name] = {"li_rich_witness_x": witness, "maximum_upper_margin_K": upper, "cells": records,
                         "status": "family_excluded" if upper < 0 else "unresolved"}
    return marker | {"fits": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh excess entropy shape study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned excess entropy shape method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first, marker)
        claim(RESULT, build(*inputs, marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned excess entropy shape outcome")
    if args.action == "replay":
        need(encode(build(*inputs, marker)) == RESULT.read_bytes(), "byte-identical excess entropy shape replay")
        print(digest(RESULT))
    else:
        from audit_shape import audit
        sys.stdout.buffer.write(encode(audit(*inputs, read(RESULT), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
