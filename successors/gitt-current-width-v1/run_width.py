"""Freeze and replay the minimum current-integral radius fractions."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
JOINT = HERE.with_name("gitt-joint-current-v1")
sys.path.insert(0, str(JOINT))
import run_joint as parent
from run_joint import OWNER, claim, digest, encode, need, read
from width import minimize_width

RECEIPT = "docs/results/2026/11-27/gitt-joint-current-verification.json"
METHOD = ("README.md", "protocol.json", "width.py", "run_width.py",
          "audit_width.py", "tests/test_width.py")
FREEZE = HERE / "freeze.json"
FOLDER = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    need(digest(OWNER / RECEIPT) == pin, "pinned joint-current receipt")
    receipt = read(OWNER / RECEIPT)
    need(receipt["status"] == "PASS", "accepted joint-current evidence")
    for name, expected in receipt["files_sha256"].items():
        need(digest(OWNER / name) == expected, f"unchanged parent file {name}")
    joint, scope, pool_spec, upstream, pool, prior, inverse, old_freeze = parent.bind()
    prefix = str(JOINT.relative_to(OWNER))
    need(receipt["study"] == joint["study"]
         and set(plan["offset_spans_and_rate_multiples"]) == {"0", joint["absolute_offset_span_control_mAh"]},
         "same half-step reference and parent scope")
    marker = parent.admit(joint, old_freeze, receipt["files_sha256"][prefix + "/freeze.json"])
    previous = parent.recorded(marker, receipt["files_sha256"][prefix + "/results/study.json"])
    freeze = {"study": plan["study"], "before_first_width_optimization": True,
              "parent_receipt_sha256": pin, "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, scope, pool_spec, upstream, pool, prior, inverse, previous, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "external pin and exact frozen width method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    study = FOLDER / "study.json"
    need(read(FOLDER / "first-attempt.json") == marker, "original width attempt marker")
    need(digest(study) == pin, "external pin for first width result")
    return read(study)


def parent_controls(old, inverse, joint, direction, span, rate):
    if span == 0:
        at_zero = old["zero_offset_rate"][direction]
        at_full = joint["directed"][direction]["minimum_offset_span_mAh"]
        return at_zero is not None and Q(at_zero) <= rate, Q(at_full) == 0
    at_zero = inverse["trapezoid_" + direction]["minimum_rate"]
    at_full = joint["directed"][direction]["minimum_half_step_rate"]
    return Q(at_zero) <= rate, Q(at_full) <= rate


def calculate(plan, scope, upstream, pool, prior, inverse, previous, pin):
    selected, charges = parent.run_inverse.samples(scope, upstream, pool)
    keys = [[r["rest_label_minutes"], r["pulse"]] for r in selected]
    need(keys == previous["window_identities"], "same 39 source windows")
    labels = scope["labels_minutes"]
    models = {}
    for policy, families in previous["models"].items():
        models[policy] = {}
        for family, joint in families.items():
            old = prior["models"][policy][family]
            inverse_case = inverse["models"][policy][family]
            reference = Q(joint["reference_rate"])
            bands = dict(zip(("inner", "outer"),
                             parent.run_inverse.parent.prepare(selected, charges, labels, policy, family),
                             strict=True))
            spans = {}
            for span, rates in plan["offset_spans_and_rate_multiples"].items():
                panel = {}
                for multiple in rates:
                    rate = reference * Q(multiple)
                    directed = {}
                    for direction, rows in bands.items():
                        fraction, coordinates, states = minimize_width(rows, len(labels), Q(span), rate)
                        full = fraction is not None
                        controls = parent_controls(old, inverse_case, joint, direction, Q(span), rate)
                        need((fraction == 0, full) == controls, "unchanged trapezoidal and joint-current endpoints")
                        proof = parent.witness(rows, coordinates, len(labels), rate, states) if full else None
                        if full:
                            need(max(proof["offsets_mAh"]) <= Q(span), "feasible offset span")
                        directed[direction] = {"minimum_radius_fraction": fraction, "witness": proof,
                                               "states_examined": states}
                    lower = directed["outer"]["minimum_radius_fraction"]
                    upper = directed["inner"]["minimum_radius_fraction"]
                    need(upper is None or lower is not None and lower <= upper, "directed minimum ordering")
                    status = ("excluded_at_full_width" if lower is None else
                              "compatible" if upper is not None else "unresolved")
                    panel[multiple] = {"slope_rate_limit": rate, "directed": directed, "classification": status}
                spans[span] = panel
            models[policy][family] = {"reference_rate": reference, "spans": spans}
    return {"study": plan["study"], "freeze_sha256": pin, "window_identities": keys, "models": models}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, scope, _, upstream, pool, prior, inverse, previous, freeze = bind()
    if args.action == "seal":
        need(not FOLDER.exists(), "width study already attempted")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    study = FOLDER / "study.json"
    if args.action == "capture":
        FOLDER.mkdir()
        claim(FOLDER / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    outcome = calculate(plan, scope, upstream, pool, prior, inverse, previous, args.freeze_sha256)
    if args.action == "capture":
        claim(study, outcome)
    else:
        need(study.read_bytes() == encode(outcome), "byte-identical width replay")
    print(digest(study))


if __name__ == "__main__":
    main()
