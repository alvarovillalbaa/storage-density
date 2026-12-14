"""Certify graphical reading margins for two retuned quintic entropy laws."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
DEGREE_SIX = HERE.with_name("lfp-entropy-degree-six-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/lfp-entropy-degree-six-verification.json"
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(DEGREE_SIX))
import run_degree_six
from study import claim, digest, encode, need, read


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["degree_six_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified degree-six predecessor")
    paths = receipt["files_sha256"] | {str(RECEIPT.relative_to(OWNER)): pin}
    for path, want in paths.items():
        src = OWNER / path
        need(src.is_relative_to(OWNER) and src.resolve() == src and digest(src) == want,
             "confined exact input")
    inherited, ref, t0, fit, method = run_degree_six.bind()
    need(read(run_degree_six.FREEZE) == method and
         digest(run_degree_six.FREEZE) == receipt["freeze_sha256"] and
         digest(run_degree_six.RESULT) == receipt["study_sha256"], "same frozen predecessor")
    names = ("README.md", "protocol.json", "run_margin.py", "audit_margin.py")
    method = {"study": plan["study"], "source_sha256": paths,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return inherited | plan, ref, t0, fit, method


def case_plan(plan, name):
    case = plan["cases"][name]
    return plan | {"closure_targets": case["closure_targets"],
                   "arms": {"quintic": {"quartic_curvature_amplitude": "0",
                                        "300_C_tilt_bracket": case["300_C_tilt_bracket"]}},
                   "figure6_holdout": plan["figure6_holdout"] | {
                       "slope_root_bisections": plan["slope_root_bisections"]}}


def compare(plan, record):
    arm = record["arms"]["quintic"]
    if arm["warming_minimum"]["status"] != "positive" or any(
        row["status"] != "closure_certified" for row in arm["closures"].values()
    ) or arm["300_C_isotherm"]["status"] != "tangent_certified":
        return {"status": "unresolved"}

    left, right = (arm["closures"][key] for key in ("left", "right"))
    contact_bands = plan["figure6_holdout"]["li_poor_contacts"]
    upper_floor = Q(contact_bands[1][0])
    left_ceiling = Q(plan["source"]["apex_temperature_C"]["left"][1])
    upper_contact = arm["300_C_isotherm"]["coexistence_contacts"][1]
    upper_temp = left["closure_C"]
    contact_margin = [max(Q(0), upper_floor - endpoint) for endpoint in reversed(upper_contact)]
    thermal_margin = [max(Q(0), endpoint - left_ceiling) for endpoint in upper_temp]
    x_inside = all(Q(a) <= row["composition"][0] <= row["composition"][1] <= Q(b)
                   for key, row in (("left", left), ("right", right))
                   for a, b in (plan["source"]["apex_composition"][key],))
    return {"status": "certified", "closures_inside_original_x_bands": x_inside,
            "closures_inside_original_temperature_bands": [row["temperature_inside_reading"]
                                                           for row in (left, right)],
            "contacts_inside_original_bands": arm["300_C_isotherm"]["contacts_inside_figure6"],
            "upper_contact_floor_drop_Li_fraction": contact_margin,
            "li_poor_apex_ceiling_rise_C": thermal_margin}


def make_model(plan, ref, t0, fit, marker):
    cases = {}
    for name in plan["cases"]:
        options = case_plan(plan, name)
        certificate = run_degree_six.make_model(options, ref, t0, fit, {})
        cases[name] = {"certificate": certificate, "graphical_margins": compare(options, certificate)}
    return marker | {"cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh quintic margin study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256,
         "pinned quintic margin method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(first, marker)
        claim(RESULT, make_model(*inputs, marker))
        print(digest(RESULT))
        return
    need(read(first) == marker and digest(RESULT) == args.study_sha256, "pinned quintic margin outcome")
    if args.action == "replay":
        need(encode(make_model(*inputs, marker)) == RESULT.read_bytes(), "byte-identical quintic margin replay")
        print(digest(RESULT))
    else:
        from audit_margin import audit
        result = audit(*inputs, read(RESULT), marker) | {"study_sha256": digest(RESULT)}
        sys.stdout.buffer.write(encode(result))


if __name__ == "__main__":
    main()
