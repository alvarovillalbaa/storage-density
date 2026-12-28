"""Evaluate frozen Hakadi witnesses on continuous within-archive charge support."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hakadi-common-gain-refinement-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-common-gain-refinement-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_continuous.py", "audit_continuous.py", "tests/test_continuous.py")

sys.path.insert(0, str(PARENT))
import run_refinement as parent
from run_refinement import CHARGE, claim, digest, encoded, load, require
from enclosure import interp as interpolate
from pulse import TICKS, parse, static_profile, summarize


def source_curves(context):
    pulse_plan, archives, static, roles = context
    points = parent.common.prior.points(static, roles)
    traces = {}
    for role in roles:
        charge, pairs = static_profile(points[role["name"]])
        volts, currents = zip(*pairs, strict=True)
        traces[role["cell"], role["label_rate_C"]] = (
            [Q(q, CHARGE) for q in charge], [Q(v, TICKS) for v in volts], [Q(i, TICKS) for i in currents],
        )
    pulses = {cell: summarize(parse(payload), pulse_plan) for cell, payload in archives.items()}
    return traces, pulses


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["refinement_receipt_sha256"]
    require(digest(RECEIPT) == pin, "pinned refinement receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == receipt["independent_audit"]["status"] == "PASS" and receipt["exact_replay"]
            and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "same verified refinement inputs")
    result = PARENT / "results/study.json"
    require(digest(result) == receipt["study_sha256"]
            and digest(PARENT / "freeze.json") == receipt["freeze_sha256"], "pinned predecessor witnesses")
    _, affine, context, source, _, method = parent.bind()
    require(method == load(PARENT / "freeze.json"), "same predecessor method")
    freeze = {"study": plan["study"], "refinement_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, affine, context, source, load(result), freeze


def sample(slow, fast, pulse, q, shift):
    x = q + shift
    v1, v2 = interpolate(slow[0], slow[1], x), interpolate(fast[0], fast[1], x)
    i1, i2 = interpolate(slow[0], slow[2], x), interpolate(fast[0], fast[2], x)
    return v1-v2, i2-i1, interpolate(*pulse, q)


def parameters(witness):
    return tuple(Q(witness[k]) for k in ("gain", "shift_Ah", "offset_V", "slope_V_per_Ah"))


def trace_knots(slow, fast, pulse, shift, lo, hi):
    interior = {lo, hi}
    for (xs, *_), delta in ((slow, shift), (fast, shift), (pulse, Q(0))):
        require(xs[0] <= lo + delta < hi + delta <= xs[-1], "complete observation support in every charge gap")
        interior.update(q-delta for q in xs[bisect_right(xs, lo+delta):bisect_left(xs, hi+delta)])
    return sorted(interior)


def local_quadratic(left, right, q0, width, gain, offset, slope):
    """Coefficients of the residual in the normalized local coordinate."""
    voltage, di, resistance = left
    dv, ddi, dr = (b-a for a, b in zip(left, right, strict=True))
    return (voltage - gain*di*resistance - offset - slope*q0,
            dv - gain*(di*dr + resistance*ddi) - slope*width,
            -gain*ddi*dr)


def analytic_piece(a, b, coefficients):
    c, d, e = coefficients
    candidates = [(a, c), (b, c+d+e)]
    if e:
        t = -d/(2*e)
        if 0 < t < 1:
            candidates.append((a+(b-a)*t, c+(d+e*t)*t))
    area = (b-a)*(c+d/2+e/3)
    return candidates, area


def primary_segments(lo, hi, origin, slow, fast, pulse, fit):
    gain, shift, offset, slope = fit
    knots = trace_knots(slow, fast, pulse, shift, lo, hi)
    previous = sample(slow, fast, pulse, knots[0], shift)
    for a, b in pairwise(knots):
        following = sample(slow, fast, pulse, b, shift)
        yield analytic_piece(a, b, local_quadratic(previous, following, a-origin, b-a, gain, offset, slope))
        previous = following


def extreme(points, upper):
    factor = -1 if upper else 1
    return min(points, key=lambda point: (factor * point[1], point[0]))


def summarize_gaps(anchors, scales, segments):
    gaps = []
    for lo, hi in pairwise(anchors):
        lower = upper = None
        enclosure = [0, 0]
        count = stationary = 0
        for candidates, area in segments(lo, hi):
            low, high = (extreme(candidates, positive) for positive in (False, True))
            lower = low if lower is None else extreme((low, lower), False)
            upper = high if upper is None else extreme((high, upper), True)
            net = area * scales
            enclosure[0] += net.numerator // net.denominator
            enclosure[1] -= -net.numerator // net.denominator
            count += 1
            stationary += len(candidates) - 2
        require(count > 0, "nonempty piecewise support")
        gaps.append({"charge_Ah": [lo, hi], "minimum_q_V": lower, "maximum_q_V": upper,
                     "pieces": count, "interior_stationary_points": stationary,
                     "work_error_pWh": enclosure})
    return gaps


def check_witness(anchors, fit_record, slow, fast, pulse, at):
    fit = parameters(fit_record)
    residuals = [at(q, anchors[0], slow, fast, pulse, fit) for q in anchors]
    anchor_max = max(map(abs, residuals))
    require(residuals == list(map(Q, fit_record["residuals_V"]))
            and anchor_max == Q(fit_record["maximum_residual_V"]), "reconstructed archived anchor residuals")
    return fit, anchor_max


def primary_residual(q, origin, slow, fast, pulse, fit):
    gain, shift, offset, slope = fit
    voltage, di, resistance = sample(slow, fast, pulse, q, shift)
    return voltage - gain*di*resistance - offset - slope*(q-origin)


def evaluate(plan, affine, context, source, archived, marker,
             read_curves=source_curves, segmenter=primary_segments, at=primary_residual):
    anchors = list(map(Q, affine["anchors_Ah"]))
    traces, pulses = read_curves(context)
    threshold = Q(affine["comparison_residual_V"])
    scale = plan["work_units_per_Wh"]
    require(scale == 10**12, "pico watt-hour integral enclosure")
    outcomes = {}
    for cell in affine["cells"]:
        key = str(cell)
        slow, fast = traces[cell, 1], traces[cell, 2]
        archived_affine = source["cells"][key]
        charge = [p["charge_Ah"][affine["pulse_charge_model"]] for p in pulses[cell]]
        cases = {}
        for index, window in enumerate(affine["response_windows"]):
            resistance = [p["response"][window]["resistance_ohm"] for p in pulses[cell]]
            pulse = charge, resistance
            require([interpolate(*pulse, q) for q in anchors]
                    == list(map(Q, archived_affine["windows"][window]["anchor_response_ohm"])),
                    "same archived pulse response at all anchors")
            spec = archived["windows"][window]
            witnesses = {f"{window}/separate": spec["separate"][key]["witnesses"][0],
                         f"{window}/common": spec["shared"]["witnesses"][affine["cells"].index(cell)]}
            if index == 0:
                witnesses["zero_gain"] = archived_affine["zero"]["witness"]
            for name, witness in witnesses.items():
                fit, anchor_max = check_witness(anchors, witness, slow, fast, pulse, at)
                sections = summarize_gaps(
                    anchors, scale, lambda a, b: segmenter(a, b, anchors[0], slow, fast, pulse, fit)
                )
                extrema = [point for gap in sections for point in (gap["minimum_q_V"], gap["maximum_q_V"])]
                where, value = min(extrema, key=lambda p: (-abs(p[1]), p[0]))
                require(abs(value) >= anchor_max, "continuous maximum contains anchor maximum")
                work = [sum(s["work_error_pWh"][i] for s in sections) for i in range(2)]
                cases[name] = {"anchor_max_V": anchor_max, "dense_max_V": abs(value),
                               "worst_charge_Ah": where, "signed_worst_residual_V": value,
                               "passes_threshold_at_anchors": anchor_max <= threshold,
                               "passes_threshold_continuously": abs(value) <= threshold,
                               "work_error_Wh_enclosure": [Q(w, scale) for w in work], "gaps": sections}
        outcomes[key] = cases
    return {**marker, "anchors_Ah": anchors, "threshold_V": threshold, "cells": outcomes}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, affine, context, source, archived, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh continuous residual study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == method, "pinned continuous residual method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        require(load(first) == marker and digest(result) == args.study_sha256, "pinned continuous residual capture")
    if args.action == "audit":
        from audit_continuous import audit
        print(encoded(audit(plan, affine, context, source, archived, marker, result, evaluate)).decode(), end="")
        return
    calculation = evaluate(plan, affine, context, source, archived, marker)
    if args.action == "capture":
        claim(result, calculation)
    else:
        require(result.read_bytes() == encoded(calculation), "byte-identical continuous residual replay")
    print(digest(result))


if __name__ == "__main__":
    main()
