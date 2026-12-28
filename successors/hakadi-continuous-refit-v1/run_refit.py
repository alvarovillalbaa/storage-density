"""Fit the Hakadi voltage residual over continuous charge at fixed shifts."""

import argparse
from bisect import bisect_left
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
CONTINUOUS = HERE.with_name("hakadi-continuous-residual-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/hakadi-continuous-residual-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_refit.py", "audit_refit.py", "tests/test_refit.py")

sys.path.insert(0, str(CONTINUOUS))
import run_continuous as parent
from run_continuous import claim, digest, encoded, load, require
from run_common import parent as affine_fit


def bind():
    plan = load(HERE / "protocol.json")
    pin = plan["continuous_receipt_sha256"]
    require(digest(RECEIPT) == pin, "pinned continuous receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
            and receipt["exact_replay"] and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "same verified continuous sources and method")
    previous_path = CONTINUOUS / "results/study.json"
    require(digest(previous_path) == receipt["study_sha256"]
            and digest(CONTINUOUS / "freeze.json") == receipt["freeze_sha256"], "pinned continuous predecessor results")
    _, affine, context, source, archived, method = parent.bind()
    require(load(CONTINUOUS / "freeze.json") == method, "same continuous predecessor method")
    freeze = {"study": plan["study"], "continuous_receipt_sha256": pin,
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, affine, context, source, archived, load(previous_path), freeze


class Curve:
    """Fixed-shift voltage and pulse product on the encoded source knots."""

    def __init__(self, anchors, slow, fast, pulse, shift):
        self.shift = shift
        self.origin = anchors[0]
        self.knots = parent.trace_knots(slow, fast, pulse, shift, anchors[0], anchors[-1])
        samples = [parent.sample(slow, fast, pulse, q, shift) for q in self.knots]
        self.voltage = [v for v, _, _ in samples]
        self.pulse = [r*i for _, i, r in samples]
        self.curvature = [(b[1]-a[1])*(b[2]-a[2]) for a, b in pairwise(samples)]

    def at(self, q):
        index = bisect_left(self.knots, q)
        require(0 <= index < len(self.knots) and (index or self.knots[0] == q), "support point in curve")
        if self.knots[index] == q:
            return self.voltage[index], self.pulse[index]
        k = index - 1
        t = (q-self.knots[k])/(self.knots[k+1]-self.knots[k])
        v = (1-t)*self.voltage[k] + t*self.voltage[k+1]
        p = (1-t)*self.pulse[k] + t*self.pulse[k+1] - self.curvature[k]*t*(1-t)
        return v, p

    def maximum(self, fit, bits):
        g, _, bias, slope = parent.parameters(fit)
        values = [v-g*p-bias-slope*(q-self.origin)
                  for q, v, p in zip(self.knots, self.voltage, self.pulse, strict=True)]
        i = max(range(len(values)), key=lambda j: abs(values[j]))
        where = cut = self.knots[i]
        signed = values[i]
        for i, shape in enumerate(self.curvature):
            curvature = -g*shape
            if not curvature:
                continue
            left, right = values[i], values[i+1]
            drift = right-left-curvature
            if not min(Q(0), -2*curvature) < drift < max(Q(0), -2*curvature):
                continue
            t = -drift/(2*curvature)
            value = left+drift*t/2
            a, b = self.knots[i], self.knots[i+1]
            q = a+t*(b-a)
            if (abs(value), -q) > (abs(signed), -where):
                where, signed = q, value
                cut = a+Q(round(t*(1 << bits)), 1 << bits)*(b-a)
        return {"absolute_V": abs(signed), "signed_V": signed, "charge_Ah": where,
                "pieces": len(self.curvature)}, cut


def finite_fit(curves, supports, mode, baselines):
    rows = []
    combined = [(Q(0), Q(0), (0,))]
    for cell, (curve, qs, (_, upper)) in enumerate(zip(curves, supports, baselines, strict=True), 1):
        values, pulses = zip(*(curve.at(q) for q in qs), strict=True)
        volts = [(v, v) for v in values]
        pulse_ranges = [(p, p) for p in pulses]
        lines = list(affine_fit.lower_lines(volts, pulse_ranges, tuple(affine_fit.contrasts(qs))))
        combined.extend((m, b-upper, (cell, *key)) for m, b, key in lines if key)
        rows.append((volts, pulse_ranges, lines))
    lower, gain, dual = affine_fit.minimum(combined, Q(0) if mode == "zero" else None)
    fits = []
    for curve, qs, (volts, pulses, lines) in zip(curves, supports, rows, strict=True):
        local, _, _ = affine_fit.minimum(lines, gain)
        fit = affine_fit.attainable(curve.shift, local, gain, volts, pulses, qs)
        fits.append({k: fit[k] for k in ("gain", "shift_Ah", "offset_V", "slope_V_per_Ah")})
    return lower, fits, dual


def optimize(plan, curves, seeds, mode, baselines):
    supports = [sorted(set(qs)) for qs in seeds]
    target = Q(plan["common_width_V"] if mode == "common" else plan["separate_width_V"])
    best = None
    history = []
    for attempt in range(plan["maximum_rounds_per_fit"]):
        lower, fits, dual = finite_fit(curves, supports, mode, baselines)
        checked = [curve.maximum(fit, plan["interior_cut_bits"]) for curve, fit in zip(curves, fits, strict=True)]
        maxima, cuts = zip(*checked, strict=True)
        candidate = max(Q(0), *(m["absolute_V"]-b[0] for m, b in zip(maxima, baselines, strict=True)))
        if best is None or candidate < best[0]:
            best = candidate, fits, maxima
        upper = best[0]
        require(0 <= lower <= upper, "certified continuous refit bracket")
        history.append({"supports": [len(qs) for qs in supports], "minimum_V": [lower, upper]})
        if upper-lower <= target:
            stop = "target"
            break
        if attempt + 1 == plan["maximum_rounds_per_fit"]:
            stop = "round_budget"
            break
        enriched = [sorted({*qs, cut}) for qs, cut in zip(supports, cuts, strict=True)]
        if enriched == supports:
            stop = "no_new_support"
            break
        supports = enriched
    return {"minimum_V": [lower, upper], "stopped": stop, "history": history,
            "supports_Ah": supports, "dual": dual,
            "witnesses": [{"fit": fit, **maximum} for fit, maximum in zip(best[1], best[2], strict=True)]}


def inputs(affine, context, source, archived, read_curves):
    anchors = list(map(Q, affine["anchors_Ah"]))
    traces, pulses = read_curves(context)
    for window in affine["response_windows"]:
        roles = []
        for i, cell in enumerate(affine["cells"]):
            slow, fast = traces[cell, 1], traces[cell, 2]
            pulse = ([row["charge_Ah"][affine["pulse_charge_model"]] for row in pulses[cell]],
                     [row["response"][window]["resistance_ohm"] for row in pulses[cell]])
            old = source["cells"][str(cell)]["windows"][window]
            require([parent.interpolate(*pulse, q) for q in anchors] == list(map(Q, old["anchor_response_ohm"])),
                    "same pulse resistances at archived anchors")
            fit = archived["windows"][window]["shared"]["witnesses"][i]
            shift = Q(fit["shift_Ah"])
            require(abs(shift) <= Q(affine["shared_shift_radius_Ah"]), "registered archived shift")
            roles.append((slow, fast, pulse, shift))
        yield window, anchors, roles


def threshold_status(fit, ceiling):
    lower, upper = map(Q, fit["minimum_V"])
    if lower > ceiling:
        return "excluded"
    return "attained" if upper <= ceiling else "unresolved"


def evaluate(plan, affine, context, source, archived, previous, marker):
    windows = {}
    ceiling = Q(affine["comparison_residual_V"])
    no_penalty = (Q(0), Q(0))
    for window, anchors, roles in inputs(affine, context, source, archived, parent.source_curves):
        curves = [Curve(anchors, *role) for role in roles]
        single = {}
        for cell, curve in zip(map(str, affine["cells"]), curves, strict=True):
            seed = [*anchors, *(Q(r["worst_charge_Ah"]) for r in previous["cells"][cell].values())]
            single[cell] = outcomes = {}
            for mode in ("zero", "separate"):
                fit = optimize(plan, [curve], [seed], mode, [no_penalty])
                outcomes[mode] = {**fit, "threshold": threshold_status(fit, ceiling)}
        seeds = [[*r["zero"]["supports_Ah"][0], *r["separate"]["supports_Ah"][0]] for r in single.values()]
        baselines = [r["separate"]["minimum_V"] for r in single.values()]
        common = optimize(plan, curves, seeds, "common", baselines)
        windows[window] = {"cellwise": single, "common": common}
        print(f"Finished {window}", file=sys.stderr, flush=True)
    return {**marker, "threshold_V": ceiling, "windows": windows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, affine, context, source, archived, previous, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh continuous refit")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    require(digest(FREEZE) == args.freeze_sha256 and load(FREEZE) == freeze, "pinned continuous refit method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
    else:
        require(load(first) == marker and digest(result) == args.study_sha256, "pinned continuous refit capture")
    if args.action == "audit":
        from audit_refit import audit
        print(encoded(audit(plan, affine, context, source, archived, previous, marker, result, inputs)).decode(), end="")
        return
    value = evaluate(plan, affine, context, source, archived, previous, marker)
    if args.action == "capture":
        claim(result, value)
    else:
        require(result.read_bytes() == encoded(value), "byte-identical continuous refit replay")
    print(digest(result))


if __name__ == "__main__":
    main()
