"""Reproduce the original composition results with the corrected audit."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("lfp-calorimetry-composition-bias-v1")
FREEZE = HERE / "freeze.json"
RESULT = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_composition as original
from run_composition import claim, digest, encode, need, read
from audit_composition import audit, evaluated


def bind():
    plan = read(HERE / "protocol.json")
    *inputs, inherited = original.bind()
    before = read(original.RESULT)
    fp, sp = plan["parent_freeze_sha256"], plan["parent_study_sha256"]
    first = original.RESULT.with_name("first-attempt.json")
    need(digest(original.FREEZE) == fp and read(original.FREEZE) == inherited and digest(original.RESULT) == sp
         and read(first) == {"study": inherited["study"], "freeze_sha256": fp},
         "same preserved first composition experiment")
    files = inherited["source_sha256"] | {
        str((PARENT / name).relative_to(OWNER)): pin for name, pin in inherited["files_sha256"].items()
    }
    files.update({str(path.relative_to(OWNER)): digest(path) for path in (original.FREEZE, original.RESULT, first)})
    names = ("README.md", "deviation.md", "protocol.json", "run_corrected.py")
    return inputs, before, {"study": plan["study"], "source_sha256": files,
                            "files_sha256": {name: digest(HERE / name) for name in names}}


def reproduce(inputs, before, marker):
    result = original.build(*inputs, marker)
    need(result == before | marker, "identical verified scientific fields from the first study")
    return result


def corrected(inputs, saved, marker):
    plan, old, pair, factor, delta, fit, laws, source, refined, parents = inputs
    result = audit(plan, old, pair, factor, delta, fit, laws, source["inputs"], refined, parents, saved, marker)
    independent, shared = (saved["allocation"][key] for key in ("0", "1"))
    need(independent["lower_bound_pair"] == shared["lower_bound_pair"]
         and independent["best_gain_halfwidth_supremum"] == shared["best_gain_halfwidth_supremum"],
         "same endpoint allocation bracket and attaining pair")
    x, y = map(Q, independent["lower_bound_pair"])
    radius = Q(plan["total_composition_halfwidth"])
    for row in refined["inputs"].values():
        polynomial = [tuple(map(Q, col)) for col in row["enthalpy_power_coefficients_J_mol"]]
        slope = tuple(map(Q, row["enthalpy_slope_J_mol"]))
        polynomial[1] = polynomial[1][0] - slope[1], polynomial[1][1] - slope[0]
        derivative = [tuple(k * v for v in col) for k, col in enumerate(polynomial) if k]
        need(evaluated(derivative, x + radius)[0] > 0 > evaluated(derivative, y - radius)[1],
             "all four certified witness curves rise at the left sample and fall at the right")
    return result | {"witness_endpoint_derivative_signs": 2 * len(refined["inputs"]),
                     "same_bracket_for_continuous_allocation": True}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    inputs, before, method = bind()
    if args.action == "seal":
        need(not RESULT.parent.exists(), "fresh corrected composition study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned composition method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    attempt = RESULT.with_name("first-attempt.json")
    if args.action == "capture":
        RESULT.parent.mkdir()
        claim(attempt, marker)
        claim(RESULT, reproduce(inputs, before, marker))
        print(digest(RESULT))
        return
    need(read(attempt) == marker and digest(RESULT) == args.study_sha256, "pinned composition result")
    if args.action == "replay":
        need(encode(reproduce(inputs, before, marker)) == RESULT.read_bytes(), "byte-identical composition replay")
        print(args.study_sha256)
    else:
        sys.stdout.buffer.write(encode(corrected(inputs, read(RESULT), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
