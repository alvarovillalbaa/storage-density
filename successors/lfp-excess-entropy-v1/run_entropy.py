"""Construct and certify a composition-dependent thermal correction."""

import argparse
from fractions import Fraction as Q
from itertools import groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-temperature-transfer-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-temperature-transfer-verification.json"
PREVIOUS = HERE.with_name("lfp-temperature-transfer-v1.0.1")
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"
SIDES = ("left", "right")

sys.path.insert(0, str(PARENT))
import run_temperature as prior
from study import Interval as I, claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["temperature_transfer_receipt_sha256"]
    proof = read(RECEIPT)
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"]
         and proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified transfer receipt")
    inputs = proof["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in inputs.items():
        src = OWNER / path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want, "confined exact input")
    old, fits, old_freeze = prior.bind()
    need(read(prior.FREEZE) == old_freeze and digest(PREVIOUS / "freeze.json") == proof["freeze_sha256"]
         and digest(PREVIOUS / "results/study.json") == proof["study_sha256"], "same frozen transfer")
    source = plan["source"]
    figure = old["figure6"]
    need(source["pdf_sha256"] == figure["source_sha256"] and source["pdf_page_one_based"] == figure["pdf_page_one_based"]
         and source["apex_temperature_C"] == figure["apex_C"], "same graphical temperature source")
    ref = Q(old["reference_temperature_C"])
    freeze = {"study": plan["study"], "source_sha256": inputs, "files_sha256": {
        name: digest(HERE / name) for name in ("README.md", "protocol.json", "run_entropy.py", "audit_entropy.py")}}
    return plan, ref, ref+Q(old["kelvin_offset"]), fits, read(PREVIOUS / "results/study.json"), freeze


def multiply(left, right):
    result = [I(0) for _ in range(len(left)+len(right)-1)]
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            result[i+j] += a*b
    return result


def difference(left, right):
    return [a-b for a, b in zip(left, right, strict=True)]


def warming(a, b):
    return [I(1), I(a), I(b-a), I(-b)]


def evaluate(poly, x):
    value = Q(0)
    for coefficient in reversed(poly):
        value = value*x+coefficient
    return value


def bounds(contacts):
    return contacts[0][0], contacts[1][1]


def select_coefficients(plan, ref, t0, excess, gaps):
    source = plan["source"]
    midpoint = [(c.lo+c.hi)/2 for c in excess]
    mesh = {}
    for side, contact in gaps.items():
        lo, hi = bounds(contact)
        n = plan["mesh_segments_per_gap"]
        delta = Q(source["fit_temperature_C"][side])-ref
        nodes = [lo+(hi-lo)*Q(i, n) for i in range(n+1)]
        mesh[side] = [(x, (t0*evaluate(midpoint, x)/delta-1)/(x*(1-x))) for x in nodes]

    def intercept(side, slope):
        return max(y-slope*x for x, y in mesh[side])

    lo, hi = map(Q, plan["slope_search_interval"])
    if not (intercept("right", lo) > intercept("left", lo) and intercept("right", hi) < intercept("left", hi)):
        return None
    for _ in range(plan["slope_search_bisections"]):
        mid = (lo+hi)/2
        if intercept("right", mid) > intercept("left", mid):
            lo = mid
        else:
            hi = mid
    d = plan["coefficient_rounding_denominator"]
    slope = Q(round((lo+hi)/2*d), d)
    intercept_mean = sum(intercept(side, slope) for side in SIDES)/2
    return Q(round(intercept_mean*d), d), slope


def positive(proof):
    return not proof["pending"] and all(cell["sign"] == 1 for cell in proof["leaves"].values())


def exclude_quadratic(plan, ref, t0, excess, gaps, previous):
    support_x = sum(map(Q, previous["gaps"]["left"]["maximum_x"]))/2
    need(bounds(gaps["left"])[0] < support_x < bounds(gaps["left"])[1] < bounds(gaps["right"])[0],
         "ordered exclusion domains")
    left_upper = Q(plan["source"]["apex_temperature_C"]["left"][1])-ref
    right_lower = Q(plan["source"]["apex_temperature_C"]["right"][0])-ref
    value = prior.enclosure(excess, support_x, support_x).lo
    floor = (t0*value/left_upper-1)/(support_x*(1-support_x))
    rate = warming(floor, Q(0)) + [I(0)]*(len(excess)-4)
    condition = difference([I(right_lower)*c for c in rate], [I(t0)*c for c in excess])
    cover = prior.derivative_cover(plan, condition, bounds(gaps["right"]))
    return {"status": "excluded" if positive(cover) else "unresolved", "left_witness_x": support_x,
            "lower_bound_on_a_plus_b_x": floor, "right_temperature_curvature_cover": cover}


def compare_closure(plan, ref, t0, excess, rate, pair, side):
    stationary = difference(multiply(prior.derivative(excess), rate), multiply(excess, prior.derivative(rate)))
    outer = bounds(pair)
    cover = prior.derivative_cover(plan, stationary, outer)
    result = {"stationary_cover": cover, "status": "stationary_cover_unresolved"}
    if cover["pending"]:
        return result
    regions = [(outer[0], outer[0])]
    for sign, cells in groupby(sorted(cover["leaves"]), key=lambda tag: cover["leaves"][tag]["sign"]):
        if sign == 0:
            pieces = [prior.cell_range(outer, tag) for tag in cells]
            regions.append((pieces[0][0], pieces[-1][1]))
    regions.append((outer[1], outer[1]))

    def temperature(x, y):
        return I(ref)+I(t0)*prior.enclosure(excess, x, y)/prior.enclosure(rate, x, y)

    candidates = []
    for lo, hi in regions:
        middle = (lo+hi)/2
        candidates.append({"composition": [lo, hi], "closure_C": [temperature(middle, middle).lo, temperature(lo, hi).hi]})
    result.update({"candidates": candidates, "status": "maximum_unresolved"})
    winner = max(range(len(candidates)), key=lambda i: candidates[i]["closure_C"][0])
    best = candidates[winner]
    if best["closure_C"][0] <= max(c["closure_C"][1] for i, c in enumerate(candidates) if i != winner):
        return result
    a, b = best["composition"]
    slope = prior.enclosure(prior.derivative(stationary), a, b)
    if not (pair[0][1] < a < b < pair[1][0] and slope.hi < 0 and best["closure_C"][0] > ref):
        return result
    xlo, xhi = map(Q, plan["source"]["apex_composition"][side])
    tlo, thi = map(Q, plan["source"]["apex_temperature_C"][side])
    return result | best | {"status": "closure_certified", "stationary_derivative": slope.bounds(),
                            "temperature_inside_reading": tlo <= best["closure_C"][0] <= best["closure_C"][1] <= thi,
                            "composition_intersects_reading": max(a, xlo) <= min(b, xhi)}


def build(plan, ref, t0, fits, previous, marker):
    results = {}
    for name, fit in fits.items():
        excess = prior.cooling_polynomial(fit["coefficients"])
        excess[0] -= I(1)
        a, b, c, d = fit["contacts"]
        gaps = {"left": (a, b), "right": (c, d)}
        constant = exclude_quadratic(plan, ref, t0, excess, gaps, previous["fits"][name])
        coefficients = select_coefficients(plan, ref, t0, excess, gaps)
        cubic = {"status": "selection_unresolved", "coefficients": coefficients}
        if coefficients is not None:
            rate = warming(*coefficients)
            check = prior.derivative_cover(plan, rate, (Q(0), Q(1)))
            cubic.update({"status": "warming_certified" if positive(check) else "warming_unresolved", "warming_cover": check})
            if positive(check):
                cubic["gaps"] = {side: compare_closure(plan, ref, t0, excess, pair=pair, rate=rate, side=side)
                                 for side, pair in gaps.items()}
        results[name] = {"quadratic_and_nonnegative_slope": constant, "cubic": cubic}
    return marker | {"fits": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh excess entropy study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned excess entropy method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first, marker)
        claim(RESULT, build(*inputs, marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned excess entropy outcome")
    if args.action == "replay":
        need(encode(build(*inputs, marker)) == RESULT.read_bytes(), "byte-identical excess entropy replay")
        print(digest(RESULT))
    else:
        from audit_entropy import audit
        sys.stdout.buffer.write(encode(audit(*inputs, read(RESULT), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
