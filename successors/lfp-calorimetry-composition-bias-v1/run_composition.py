"""Certify gain limits when composition errors have a common component."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import ceil, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-calorimetry-three-reads-v1")
RECEIPT = OWNER / "docs/results/2026/12-04/lfp-calorimetry-three-reads-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_three_reads as parent
from run_three_reads import I, claim, digest, enclosure, encode, heat_curves, need, poly_value, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["three_reads_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified composition grid and heat laws")
    files = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in files.items():
        src = OWNER / path
        need(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == want,
             "confined verified composition inputs")
    old, pair, factor, delta, fit, laws, source, refined, inherited = parent.bind()
    need(read(parent.FREEZE) == inherited and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(parent.RESULT) == receipt["study_sha256"], "same audited grid and readouts")
    parents = read(parent.RESULT)
    need(Q(plan["total_composition_halfwidth"]) == Q(old["composition_halfwidth"])
         and Q(plan["independent_heat_error_per_read_J_mol"]) == Q(old["independent_heat_error_per_read_J_mol"]),
         "same total error envelope as predecessor")
    own = ("README.md", "protocol.json", "run_composition.py", "audit_composition.py")
    return plan, old, pair, factor, delta, fit, laws, source, refined, parents, {
        "study": plan["study"], "source_sha256": files, "files_sha256": {p: digest(HERE / p) for p in own},
    }


def extrema(poly, a, b, rounds):
    p, q = (poly_value(poly, t) for t in (a, b))
    minimum = I(min(p.lo, q.lo), min(p.hi, q.hi))
    if a == b:
        return p, p
    derivative = [I(k) * c for k, c in enumerate(poly) if k]
    if poly_value(derivative, b).lo >= 0:
        return minimum, q
    if poly_value(derivative, a).hi <= 0:
        return minimum, p
    # The derivative is decreasing. Exclude one half only with a uniform sign.
    left, right = a, b
    for _ in range(rounds):
        if left == right:
            break
        middle = (left + right) / 2
        slope = poly_value(derivative, middle)
        if slope.lo > 0:
            left = middle
        elif slope.hi < 0:
            right = middle
        else:
            break
    maximum = I(poly_value(poly, (left + right) / 2).lo, enclosure(poly, left, right).hi)
    return minimum, maximum


def differential(left, right, shared, residual, heat):
    # Strict concavity makes the contrast decrease with a common shift.
    amin, amax = heat(left + shared, residual)
    bmin, bmax = heat(right + shared, residual)
    low = bmin - amax
    amin, amax = heat(left - shared, residual)
    bmin, bmax = heat(right - shared, residual)
    high = bmax - amin
    need(low.lo <= low.hi <= high.lo <= high.hi, "nested attainable differential intervals")
    return ((low.lo, high.hi), (low.hi, high.lo))


def gained(interval, gain):
    lo, hi = interval
    return lo - gain * abs(lo), hi + gain * abs(hi)


def separation(a, b):
    return max(Q(0), a[0] - b[1], b[0] - a[1])


def supremum(a, b, cutoff):
    values = []
    for lo, hi in ((a[0], b[1]), (b[0], a[1])):
        margin = lo - hi - cutoff
        if margin > 0:
            values.append(margin / (abs(lo) + abs(hi)))
    return max(values, default=Q(0))


def build(plan, old, pair, factor, delta, fit, laws, source, refined, parents, marker):
    radius = Q(plan["total_composition_halfwidth"])
    cutoff = 4 * Q(plan["independent_heat_error_per_read_J_mol"])
    scale = plan["gain_bracket_units_per_one"]
    xs = parent.compositions(old, pair)
    need(xs == list(map(Q, parents["nominal_compositions"])), "unchanged registered nominal compositions")
    spacing = Q(pair["minimum_nominal_pair_spacing"])
    designs = [(x, y) for x, y in combinations(xs, 2) if y - x >= spacing]
    target, alternatives = pair["target_law"], pair["alternative_laws"]
    polys = {}
    for law, (parts, slope_radius) in heat_curves(refined["inputs"]).items():
        poly = list(parts)
        poly[1] += I(-slope_radius, slope_radius)
        left, right = xs[0] - radius, xs[-1] + radius
        outer, inner = (tuple(map(Q, p)) for p in refined["inputs"][law]["contacts"])
        need(outer[1] < left < right < inner[0]
             and enclosure([I(k * (k - 1)) * c for k, c in enumerate(poly) if k > 1], left, right).hi < 0,
             "strictly concave centered enthalpy inside all coexistence contacts")
        polys[law] = poly

    @lru_cache(maxsize=4096)
    def heat(law, center, width):
        return extrema(polys[law], center - width, center + width, plan["stationary_enclosure_rounds"])

    results = {}
    for fraction in plan["common_fractions"]:
        shared = radius * Q(fraction)
        residual = radius - shared
        need(0 <= shared <= radius, "valid composition error allocation")
        scores = []
        for x, y in designs:
            bands = {law: differential(x, y, shared, residual,
                                       lambda center, width: heat(law, center, width)) for law in polys}
            measures = [min(supremum(bands[target][i], bands[law][i], cutoff) for law in alternatives)
                        for i in (0, 1)]
            need(measures[0] <= measures[1], "nested gain supremum bounds")
            scores.append((*measures, x, y, bands))
        lower, _, x, y, witness = max(scores, key=lambda a: a[0])
        upper = max(s[1] for s in scores)
        lo = Q(floor(lower * scale), scale)
        hi = Q(ceil(upper * scale), scale)
        indicated = {law: gained(bands[0], lo) for law, bands in witness.items()}
        margin = min(separation(indicated[target], indicated[law]) for law in alternatives)
        ticks = plan["gap_report_units_per_J_mol"]
        results[fraction] = {"common_halfwidth": shared, "independent_halfwidth": residual,
                             "best_gain_halfwidth_supremum": [lo, hi], "lower_bound_pair": [x, y],
                             "witness_guaranteed_differential_gap_J_mol": Q(floor(margin * ticks), ticks)}
    return marker | {"grid_points": len(xs), "pairs_evaluated_per_allocation": len(designs), "allocation": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh composition study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned composition method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    attempt = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(attempt, marker)
        claim(RESULT, build(*inputs, marker))
        print(digest(RESULT))
        return
    need(read(attempt) == marker and digest(RESULT) == args.study_sha256, "pinned composition result")
    if args.action == "replay":
        need(encode(build(*inputs, marker)) == RESULT.read_bytes(), "byte-identical composition replay")
        print(args.study_sha256)
    else:
        from audit_composition import audit
        sys.stdout.buffer.write(encode(audit(*inputs, read(RESULT), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
