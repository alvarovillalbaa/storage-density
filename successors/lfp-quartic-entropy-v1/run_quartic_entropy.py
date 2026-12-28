"""Construct and test monotone quartic-entropy corrections for LiₓFePO₄."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.with_name("lfp-excess-entropy-shape-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-excess-entropy-shape-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(PREVIOUS))
import run_shape
from study import Interval as I, claim, digest, encode, need, read

entropy = run_shape.previous
prior = entropy.prior


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["shape_receipt_sha256"]
    proof = read(RECEIPT)
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"]
         and proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified cubic-entropy receipt")
    paths = proof["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in paths.items():
        src = OWNER / path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want, "confined exact input")
    _, source, ref, t0, fits, _, old = run_shape.bind()
    need(read(run_shape.FREEZE) == old and digest(run_shape.FREEZE) == proof["freeze_sha256"]
         and digest(run_shape.RESULT) == proof["study_sha256"], "same frozen cubic exclusion")
    method = {"study": plan["study"], "source_sha256": paths, "files_sha256": {
        name: digest(HERE / name) for name in ("README.md", "protocol.json", "run_quartic_entropy.py", "binodal.py", "audit_quartic_entropy.py")}}
    return plan | {"source": source}, ref, t0, fits, method


def cells(low, high, n):
    step = (high-low)/n
    return [(low+i*step, low+(i+1)*step) for i in range(n)]


def composition_product(low, high):
    # x(1-x) is positive inside the composition domain.
    values = low*(1-low), high*(1-high)
    return I(min(values), Q(1, 4) if low <= Q(1, 2) <= high else max(values))


def exclusion(plan, ref, t0, name, excess, gaps):
    options = plan["monotone_heating_screen"]
    n = options["cells_per_composition_axis"]
    xlo, xhi = map(Q, options["li_poor_x_domains"][name])
    w = Q(options["test_warming_at_x"])
    ylo, yhi = entropy.bounds(gaps["right"])
    need(entropy.bounds(gaps["left"])[0] < xlo < xhi < w < ylo < yhi < 1, "ordered composition domains")
    benchmark = plan["source"]["apex_temperature_C"]
    d_rich = Q(benchmark["right"][0])-ref
    d_poor = [Q(t)-ref for t in benchmark["left"]]
    need(0 < d_rich < min(d_poor), "positive temperature deltas")
    deriv = prior.derivative(excess)
    rich = [(I(y0, y1), (I(t0/d_rich)*prior.enclosure(excess, y0, y1)-I(1))/composition_product(y0, y1))
            for y0, y1 in cells(ylo, yhi, n)]
    records = []
    for l, h in cells(xlo, xhi, n):
        x = I(l, h)
        p_x = composition_product(l, h)
        p_prime = I(1)-I(2)*x
        value = prior.enclosure(excess, l, h)
        slope = prior.enclosure(deriv, l, h)
        upper = []
        gap_to_witness = I(w)-x
        for dt in d_poor:
            v = (I(t0/dt)*value-I(1))/p_x
            m = (I(t0/dt)*slope-v*p_prime)/p_x
            maxima = []
            for y, limit in rich:
                ratio = gap_to_witness/(y-x)
                ratio_squared = ratio*ratio
                H_w = (I(1)-ratio_squared)*v+ratio*(y-I(w))*m+ratio_squared*limit
                maxima.append((I(1)+I(w*(1-w))*H_w).hi)
            scale = options["report_upper_denominator"]
            upper.append(Q((max(maxima)*scale).__ceil__(), scale))
        records.append({"li_poor_cell": [l, h], "warming_upper_by_temperature": upper})
    top = max(max(row["warming_upper_by_temperature"]) for row in records)
    return {"status": "excluded" if top < 0 else "unresolved", "maximum_warming_upper": top, "cells": records}


def construct(plan, ref, t0, excess, gaps):
    arguments = plan["quintic_witness"]
    x = Q(arguments["li_poor_x"])
    r = [(q.lo+q.hi)/2 for q in excess]
    r_derivative = [i*c for i,c in enumerate(r) if i]
    dt = Q(arguments["li_poor_temperature_C"])-ref
    p = x*(1-x)
    v = (t0*entropy.evaluate(r, x)/dt-1)/p
    m = (t0*entropy.evaluate(r_derivative, x)/dt-v*(1-2*x))/p
    lo, hi = entropy.bounds(gaps["right"])
    d_rich = Q(arguments["li_rich_temperature_C"])-ref
    n = arguments["li_rich_mesh_intervals"]
    samples = [lo+(hi-lo)*Q(i, n) for i in range(n+1)]
    c, witness = max((((t0*entropy.evaluate(r, y)/d_rich-1)/(y*(1-y))-v-m*(y-x))/(y-x)**2, y) for y in samples)
    d = arguments["coefficient_rounding_denominator"]
    coefficients = [Q(round(d*k), d) for k in (v-m*x+c*x*x, m-2*c*x, c)]
    return coefficients, witness


def build(plan, ref, t0, fits, marker):
    from binodal import compare_isotherm

    outcomes = {}
    for name, fit in fits.items():
        excess = prior.cooling_polynomial(fit["coefficients"])
        excess[0] -= I(1)
        a, b, c, d = fit["contacts"]
        gaps = {"left": (a,b), "right": (c,d)}
        ruled_out = exclusion(plan, ref, t0, name, excess, gaps)
        outcomes[name] = {"exclusion": ruled_out}
        if name == "quintic":
            coefficients, witness = construct(plan, ref, t0, excess, gaps)
            a, b, c = coefficients
            rate = list(map(I, (1, a, b-a, c-b, -c)))
            cover = prior.derivative_cover(plan, rate, (Q(0), Q(1)))
            record = {"coefficients": coefficients, "mesh_li_rich_maximizer_x": witness, "warming_cover": cover,
                      "status": "positive_warming" if entropy.positive(cover) else "warming_unresolved"}
            if entropy.positive(cover):
                record["gaps"] = {key: entropy.compare_closure(plan, ref, t0, excess, rate, pair, key)
                                  for key, pair in gaps.items()}
                record["isotherm"] = compare_isotherm(plan, ref, t0, fit, excess, coefficients, rate)
            outcomes[name]["witness"] = record
    return marker | {"fits": outcomes}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh quartic entropy study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned quartic entropy method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first, marker)
        claim(RESULT, build(*inputs, marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned quartic entropy outcome")
    if args.action == "replay":
        need(encode(build(*inputs, marker)) == RESULT.read_bytes(), "byte-identical quartic entropy replay")
        print(digest(RESULT))
    else:
        from audit_quartic_entropy import audit
        sys.stdout.buffer.write(encode(audit(*inputs, read(RESULT), marker) | {"study_sha256": digest(RESULT)}))


if __name__ == "__main__":
    main()
