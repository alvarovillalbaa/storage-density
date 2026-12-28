"""Bind the GITT archive and capture the joint-current comparisons."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "gitt-charge-offset-v1"
INVERSE = PRIOR / "half-step-rate-v1"
sys.path[:0] = [str(INVERSE), str(PRIOR)]
import run_inverse
from run_charge import OWNER, claim, digest, encode, need, read
from constraints import blocks, optimize

RECEIPT = "docs/results/2026/11-27/gitt-charge-offset-verification.json"
METHOD = ("README.md", "protocol.json", "constraints.py", "run_joint.py",
          "audit_joint.py", "tests/test_joint.py")
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"
ATTEMPT = HERE / "results/first-attempt.json"


def bind():
    plan = read(HERE / "protocol.json")
    expected = plan["parent_receipt_sha256"]
    need(digest(OWNER / RECEIPT) == expected, "parent alignment receipt pin")
    receipt = read(OWNER / RECEIPT)
    spec, scope, pool_spec, upstream, pool, previous, meta = run_inverse.bind()
    need(receipt["studies"] == [scope["study"], spec["study"]] and receipt["status"] == "PASS",
         "both parent alignment outcomes accepted")
    pins = read(PRIOR / "freeze.json")["input_files_sha256"] | {RECEIPT: expected}
    for directory in (PRIOR, INVERSE):
        base = directory.relative_to(OWNER)
        for name in ("freeze.json", "results/study.json", "results/first-attempt.json", "results/audit.json"):
            path = str(base / name)
            want = receipt["files_sha256"][path]
            need(digest(OWNER / path) == want, "pinned parent artifact")
            pins[path] = want
        pins.update({str(base / file): h for file, h in read(directory / "freeze.json")["files_sha256"].items()})
    digest_inverse = pins[str(run_inverse.FREEZE.relative_to(OWNER))]
    stamp = run_inverse.admit(spec, meta, digest_inverse)
    inverse = run_inverse.recorded(stamp, pins[str(run_inverse.STUDY.relative_to(OWNER))])
    need(plan["absolute_offset_span_control_mAh"] == scope["threshold_span_mAh"], "same half-step width")
    freeze = {"study": plan["study"], "before_first_joint_current": True, "inputs_sha256": pins,
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, scope, pool_spec, upstream, pool, previous, inverse, freeze


def witness(rows, values, files, rate, states):
    offsets, coordinates = values[:files], values[files:]
    mix = [(values[j] - values[i] - lo) / (hi - lo) if hi != lo else Q(0)
           for i, j, lo, hi in blocks(rows, files)]
    slopes = [max(other.slope[0] - rate * abs(q - p)
                  for other, p in zip(rows, coordinates, strict=True)) for q in coordinates]
    need(all(0 <= m <= 1 for m in mix) and all(row.slope[0] <= v <= row.slope[1]
         for row, v in zip(rows, slopes, strict=True)), "one current and slope witness")
    return {"offsets_mAh": offsets, "corrected_charges_mAh": coordinates, "block_mixtures": mix,
            "slope_values_uV_per_sqrt_s": slopes, "states_examined": states}


def decision(lower, upper, limit):
    return "compatible" if upper <= limit else "excluded" if lower > limit else "unresolved"


def calculate(plan, scope, upstream, pool, previous, inverse, pin):
    selected, charges = run_inverse.samples(scope, upstream, pool)
    labels = scope["labels_minutes"]
    files = len(labels)
    half = Q(plan["absolute_offset_span_control_mAh"])
    models = {}
    for policy, cases in previous["models"].items():
        models[policy] = {}
        for family, original in cases.items():
            inner, outer = run_inverse.parent.prepare(selected, charges, labels, policy, family)
            span_case = original["multiples"]["1"]["models"]
            rate_case = inverse["models"][policy][family]
            reference = Q(original["reference_rate"])
            results = {}
            for direction, rows in (("inner", inner), ("outer", outer)):
                lower = Q(span_case["intersample_outer"]["span_mAh"])
                upper = Q(span_case["trapezoid_" + direction]["span_mAh"])
                span, positions, visits = optimize(rows, files, lower, upper, upper, rate=reference)
                span_proof = witness(rows, positions, files, reference, visits)
                need(max(span_proof["offsets_mAh"]) == span, "span witness at optimum")
                lo = 1 / Q(rate_case["trapezoid_" + direction]["minimum_rate"])
                hi = 1 / Q(rate_case["intersample_outer"]["minimum_rate"])
                reciprocal, coordinates, visits = optimize(rows, files, lo, hi, half)
                rate = 1 / reciprocal
                rate_proof = witness(rows, coordinates, files, rate, visits)
                need(max(rate_proof["offsets_mAh"]) <= half, "rate witness at half-step")
                results[direction] = {
                    "minimum_offset_span_mAh": span, "span_witness": span_proof,
                    "minimum_half_step_rate": rate, "half_step_rate_multiple": rate / reference,
                    "half_step_witness": rate_proof,
                }
            lo, hi = results["outer"], results["inner"]
            span_lower, span_upper = lo["minimum_offset_span_mAh"], hi["minimum_offset_span_mAh"]
            rate_lower, rate_upper = lo["minimum_half_step_rate"], hi["minimum_half_step_rate"]
            need(span_lower <= span_upper and rate_lower <= rate_upper, "ordered directed projections")
            thresholds = {}
            for factor, point in original["multiples"].items():
                thresholds[factor] = decision(rate_lower, rate_upper, Q(point["rate_limit"]))
            need(thresholds["1"] == decision(span_lower, span_upper, half), "direct and inverse reference parity")
            models[policy][family] = {"reference_rate": reference, "directed": results, "half_step_decisions": thresholds}
    return {"study": plan["study"], "freeze_sha256": pin, "window_identities": previous["window_identities"],
            "half_step_span_mAh": half, "models": models}


def admit(plan, freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "pinned joint current method")
    return {"study": plan["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(ATTEMPT) == marker, "pinned joint current first attempt")
    need(digest(STUDY) == pin, "pinned joint current study")
    return read(STUDY)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, scope, _, upstream, pool, prior, inverse, freeze = bind()
    if args.action == "seal":
        need(not ATTEMPT.exists(), "already attempted")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(plan, freeze, args.freeze_sha256)
    if args.action == "capture":
        ATTEMPT.parent.mkdir()
        claim(ATTEMPT, marker)
        claim(STUDY, calculate(plan, scope, upstream, pool, prior, inverse, args.freeze_sha256))
    else:
        recorded(marker, args.study_sha256)
        need(STUDY.read_bytes() == encode(calculate(plan, scope, upstream, pool, prior, inverse, args.freeze_sha256)),
             "byte-identical joint current replay")
    print(digest(STUDY))


if __name__ == "__main__":
    main()
