"""Invert the whole-strip Hakadi fit at the archived error threshold."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("hakadi-robust-pulse-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-robust-pulse-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_budget.py", "audit_budget.py", "tests/test_budget.py")

sys.path.insert(0, str(PARENT))
import run_robust_pulse as robust
from run_robust_pulse import claim, digest, encoded, inputs, load, require, values


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["robust_receipt_sha256"]
    require(digest(RECEIPT) == pin, "pinned robust pulse receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
            and receipt["exact_replay"] and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "same verified robust pulse sources")
    freeze, result = PARENT / "freeze.json", PARENT / "results/study.json"
    previous_plan, affine, context, source, archived, _, method = robust.bind()
    require(digest(freeze) == receipt["freeze_sha256"] and load(freeze) == method
            and digest(result) == receipt["study_sha256"], "pinned robust pulse capture and method")
    require(Q(plan["maximum_shift_Ah"]) == Q(affine["shared_shift_radius_Ah"])
            and Q(plan["maximum_error_V"]) == Q(affine["comparison_residual_V"])
            and plan["interior_cut_bits"] == previous_plan["interior_cut_bits"], "same calibration and archive")
    marker = {"study": plan["study"], "robust_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, affine, context, source, archived, load(result), marker


def domain(family, edge, limit):
    return (-edge if family == "nominal_symmetric" else -limit), edge


def center_traces(role, low, high):
    center = (low+high)/2
    traces = tuple(([x-center for x in x_axis], v, i) for x_axis,v,i in role[:2])
    return (*traces, role[2], Q(0)), (high-low)/2


def zero_fit(anchors, role, radius):
    a, b = anchors[0], anchors[-1]
    lo, hi = a-radius, b+radius
    knots = {lo, hi, a+radius, b-radius}
    for xs, *_ in role[:2]:
        require(xs[0] <= lo <= hi <= xs[-1], "complete translated charge support")
        knots.update(xs[bisect_right(xs, lo):bisect_left(xs, hi)])
    points = []
    for x in knots:
        low, high = max(a, x-radius), min(b, x+radius)
        voltage, _ = values(role, (low, x))
        points.extend((q, voltage, x) for q in (low, high))
    summary = robust.alignment.minimax(points)
    error = summary["minimum_V"]
    slope = summary["slope_V_per_Ah"]
    return {"minimum_V": [error,error], "support": summary["support"],
            "fit": {"gain": Q(0), "offset_V": summary["intercept_V"]+slope*a, "slope_V_per_Ah": slope}}


def search(family, limit, tolerance, threshold, evaluate):
    first = Q(0) if family == "nominal_symmetric" else -limit
    probes = []

    def probe(edge):
        bounds = domain(family, edge, limit)
        fit = evaluate(*bounds)
        low, high = fit["minimum_V"]
        decision = "attained" if high <= threshold else "excluded" if low > threshold else "unresolved"
        probes.append({"edge_Ah": edge, "shift_interval_Ah": bounds, "decision": decision, "certificate": fit})
        return decision

    attained = excluded = None
    decision = probe(first)
    if decision == "attained":
        attained = first
        decision = probe(limit)
        if decision == "attained":
            attained = limit
        elif decision == "excluded":
            excluded = limit
            while excluded-attained > tolerance:
                middle = (attained+excluded)/2
                decision = probe(middle)
                if decision == "unresolved":
                    break
                if decision == "attained":
                    attained = middle
                else:
                    excluded = middle
    elif decision == "excluded":
        excluded = first
    return {"best_attained_edge_Ah": attained, "first_excluded_edge_Ah": excluded,
            "unresolved_stop": decision == "unresolved", "probes": probes}


def evaluate(plan, affine, context, source, archived, previous, marker):
    limit, tolerance, threshold = map(Q, (plan["maximum_shift_Ah"], plan["search_width_Ah"], plan["maximum_error_V"]))
    windows = {}
    zero_controls = None
    for window, anchors, roles in inputs(affine, context, source, archived, robust.parent.source_curves):
        cells = windows[window] = {}
        for cell, role in zip(map(str, affine["cells"]), roles, strict=True):
            inherited = previous["windows"][window][cell]
            full_zero = Q(inherited["fixed_zero_gain_V"])
            full_pulse = list(map(Q, inherited["cases"]["all_shifts"]["minimum_V"]))
            if cell not in plan["cells_requiring_inverse_search"]:
                require(max(full_zero, full_pulse[1]) <= threshold, "inherited attainment at full registered shift")
                cells[cell] = {"full_shift_Ah": [-limit,limit], "zero_error_V": full_zero, "pulse_error_V": full_pulse}
                continue

            def fit(low, high, pulse):
                centered, radius = center_traces(role, low, high)
                if not pulse:
                    return zero_fit(anchors, centered, radius)
                faces = robust.Faces(anchors, centered, radius)
                return robust.optimize(plan, anchors, centered, faces, None if radius else Q(0))

            if zero_controls is None:
                zero_controls = {f: search(f, limit, tolerance, threshold, lambda a,b: fit(a,b,False))
                                 for f in plan["families"]}
            pulse = {f: search(f, limit, tolerance, threshold, lambda a,b: fit(a,b,True))
                     for f in plan["families"]}
            cells[cell] = {"pulse": pulse}
            print(f"Finished {window}, cell {cell}", file=sys.stderr, flush=True)
    return {**marker, "windows": windows, "cell_1_zero_gain": zero_controls}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, affine, context, source, archived, previous, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh alignment budget study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned alignment budget method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        require(load(first) == marker and digest(study) == args.study_sha256, "pinned alignment budget capture")
    if args.action == "audit":
        from audit_budget import audit
        receipt = audit(plan, affine, context, source, archived, previous, marker, load(study))
        sys.stdout.buffer.write(encoded(receipt | {"study_sha256": args.study_sha256}))
        return
    result = evaluate(plan, affine, context, source, archived, previous, marker)
    if args.action == "capture":
        claim(study, result)
    else:
        require(study.read_bytes() == encoded(result), "byte-identical alignment budget capture")
    print(digest(study))


if __name__ == "__main__":
    main()
