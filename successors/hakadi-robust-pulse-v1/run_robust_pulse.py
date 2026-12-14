"""Fit the recorded Hakadi pulse term over continuous charge and shift."""

import argparse
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ALIGNMENT = HERE.with_name("hakadi-zero-gain-alignment-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-zero-gain-alignment-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_robust_pulse.py", "audit_robust_pulse.py",
         "tests/test_robust_pulse.py")

sys.path.insert(0, str(ALIGNMENT))
import run_alignment_envelope as alignment
from run_refit import Curve, claim, digest, encoded, inputs, load, require
from run_refit import affine_fit, parent


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["alignment_receipt_sha256"]
    require(digest(RECEIPT) == pin, "pinned zero-gain receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
            and receipt["exact_replay"] and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "same verified alignment inputs")
    baseline = ALIGNMENT / "results/study.json"
    require(digest(baseline) == receipt["study_sha256"]
            and digest(ALIGNMENT / "freeze.json") == receipt["freeze_sha256"], "pinned zero-gain alignment")
    _, affine, context, source, archived, _, _ = alignment.parent.bind()
    freeze = {"study": plan["study"], "alignment_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, affine, context, source, archived, load(baseline), freeze


def values(role, point):
    a, b, pulse, _ = role
    q, x = point
    voltage, di, resistance = parent.sample(a, b, pulse, q, x-q)
    return voltage, di*resistance


def pulse_faces(anchors, pulse):
    a, b = anchors[0], anchors[-1]
    return [a, *pulse[0][bisect_right(pulse[0], a):bisect_left(pulse[0], b)], b]


class Faces:
    def __init__(self, anchors, role, radius):
        slow, fast, pulse, _ = role
        self.q0 = anchors[0]
        self.radius = radius
        self.fixed = {}
        self.anchors = anchors
        self.traces = slow, fast, pulse
        self.sloped = {}
        for q in pulse_faces(anchors, pulse):
            low, high = q-radius, q+radius
            charges = {low, high}
            for xs, *_ in (slow, fast):
                charges.update(xs[bisect_right(xs, low):bisect_left(xs, high)])
            rows = []
            for x in charges:
                v, p = values(role, (q, x))
                rows.append((p, v, x))
            ordered = sorted(rows)
            self.fixed[q] = sorted(set(alignment.hull(ordered, True)+alignment.hull(ordered, False)))

    def maximum(self, fit, bits, shift):
        candidates = []
        shifts = (-self.radius, self.radius) if shift is None else [shift]
        for s in shifts:
            if s not in self.sloped:
                self.sloped[s] = Curve(self.anchors, *self.traces, s)
            maximum, cut = self.sloped[s].maximum({**fit, "shift_Ah": s}, bits)
            q = maximum["charge_Ah"]
            candidates.append((maximum["signed_V"], (q, q+s), (cut, cut+s)))
        if shift is None:
            gain, a, slope = (fit[k] for k in ("gain", "offset_V", "slope_V_per_Ah"))
            for q, rows in self.fixed.items():
                background = a+slope*(q-self.q0)
                for pulse, voltage, x in rows:
                    candidates.append((voltage-gain*pulse-background, (q, x), (q, x)))
        return max(candidates, key=lambda row: (abs(row[0]), -row[1][0], -row[1][1]))


def lines(support, observations):
    yield Q(0), Q(0), ()
    for i, j in combinations(range(len(support)), 2):
        if support[i][0] != support[j][0]:
            continue
        v1, p1 = observations[i]
        v2, p2 = observations[j]
        for sign in (-1, 1):
            yield (p1-p2)*sign/2, (v2-v1)*sign/2, (i, j, sign)
    for i, j, k in combinations(range(len(support)), 3):
        a, b, c = (support[h][0] for h in (i, j, k))
        if a == b or b == c:
            continue
        t = (b-a)/(c-a)
        v1, p1 = observations[i]
        v2, p2 = observations[j]
        v3, p3 = observations[k]
        for sign in (-1, 1):
            yield ((1-t)*p1+t*p3-p2)*sign/2, (v2-(1-t)*v1-t*v3)*sign/2, (i, j, k, sign)


def finite_fit(role, support, q0):
    observations = [values(role, point) for point in support]
    lower, gain, dual = affine_fit.minimum(lines(support, observations), None)
    background = alignment.minimax((q, v-gain*p, x)
                                   for (q, x), (v, p) in zip(support, observations, strict=True))
    require(background["minimum_V"] == lower, "matching exact finite certificates")
    slope = background["slope_V_per_Ah"]
    return lower, {"gain": gain, "offset_V": background["intercept_V"]+slope*q0,
                   "slope_V_per_Ah": slope}, dual


def optimize(plan, anchors, role, faces, shift):
    shifts = (-faces.radius, Q(0), faces.radius) if shift is None else [shift]
    support = sorted((q, q+s) for q in anchors for s in shifts)
    target = Q(plan["width_target_V"])
    best = None
    history = []
    for _ in range(plan["maximum_rounds_per_fit"]):
        lower, fit, dual = finite_fit(role, support, anchors[0])
        signed, point, cut = faces.maximum(fit, plan["interior_cut_bits"], shift)
        if best is None or abs(signed) < abs(best["signed_V"]):
            best = {"fit": fit, "signed_V": signed, "point_Ah": point}
        upper = abs(best["signed_V"])
        require(0 <= lower <= upper, "certified robust fit bracket")
        history.append({"support_points": len(support), "minimum_V": [lower, upper]})
        if upper-lower <= target:
            stopped = "target"
            break
        if cut in support:
            stopped = "no_new_support"
            break
        if len(history) == plan["maximum_rounds_per_fit"]:
            stopped = "round_budget"
            break
        support = sorted([*support, cut])
    return {"minimum_V": [lower, upper], "stopped": stopped, "support_Ah": support,
            "dual": dual, "witness": best, "history": history}


def evaluate(plan, affine, context, source, archived, baseline, marker):
    radius = Q(affine["shared_shift_radius_Ah"])
    result = {}
    for window, anchors, roles in inputs(affine, context, source, archived, parent.source_curves):
        result[window] = cells = {}
        for cell, role in zip(map(str, affine["cells"]), roles, strict=True):
            faces = Faces(anchors, role, radius)
            old = baseline["cells"][cell]
            shifts = {"minus_radius": -radius, "plus_radius": radius,
                      "worst_zero_gain": Q(old["worst_witness"]["shift_Ah"])}
            cases = {name: optimize(plan, anchors, role, faces, s)
                     for name, s in {"all_shifts": None, **shifts}.items()}
            lower = max(cases[key]["minimum_V"][0] for key in shifts)
            zero = Q(old["fixed_nominal"]["minimum_V"])
            zero_refit = Q(old["worst_refitted_V"][1])
            upper = min(zero_refit, cases["all_shifts"]["minimum_V"][1])
            require(lower <= upper, "certified worst refit bracket")
            cells[cell] = {"cases": cases, "fixed_zero_gain_V": zero,
                           "worst_refit_zero_gain_upper_V": zero_refit, "worst_refitted_V": [lower, upper]}
            print(f"Finished {window}, cell {cell}", file=sys.stderr, flush=True)
    return {**marker, "radius_Ah": radius, "threshold_V": Q(affine["comparison_residual_V"]), "windows": result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, affine, context, source, archived, baseline, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh robust pulse study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned robust pulse method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        require(load(first) == marker and digest(study) == args.study_sha256, "pinned robust pulse capture")
    if args.action == "audit":
        from audit_robust_pulse import audit
        print(encoded(audit(plan, affine, context, source, archived, baseline, marker, study)).decode(), end="")
        return
    result = evaluate(plan, affine, context, source, archived, baseline, marker)
    if args.action == "capture":
        claim(study, result)
    else:
        require(study.read_bytes() == encoded(result), "byte-identical robust pulse fit")
    print(digest(study))


if __name__ == "__main__":
    main()
