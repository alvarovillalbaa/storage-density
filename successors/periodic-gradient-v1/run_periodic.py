"""Transfer verified free-endpoint equilibrium thresholds to a periodic domain."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("coexistence-brackets-v1")
RECEIPT = OWNER / "docs/results/2026/11-24/coexistence-brackets-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

UNIFORM = "uniform_unique"
LOWER = "lower_energy_field"
OPEN = "unresolved_inside_bracket"
COEXISTENCE = "UNIFORM_AND_REFLECTED_MONOTONE_MINIMA_AT_CRITICAL"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def claim(path, value):
    with path.open("xb") as file:
        file.write(encode(value))


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["parent_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["status"] == "PASS", "verified free-endpoint threshold receipt")
    parent_files = ("freeze.json", "reference.md", "proposals.json", "results/study.json", "results/audit.json")
    sources = {str(RECEIPT.relative_to(ROOT)): pin}
    for path in (PARENT / name for name in parent_files):
        expected = receipt["files_sha256"][str(path.relative_to(OWNER))]
        need(path.resolve() == path and digest(path) == expected, "verified frozen threshold dependency")
        sources[str(path.relative_to(ROOT))] = expected
    data = read(PARENT / "results/study.json")
    audit = read(PARENT / "results/audit.json")
    need(audit["status"] == data["status"] == "PASS" and
         data["counts"] == audit["counts"] == receipt["counts"] and
         audit["study_sha256"] == receipt["scientific_pins"]["study"] == digest(PARENT / "results/study.json") and
         data["freeze_sha256"] == audit["freeze_sha256"] == receipt["scientific_pins"]["freeze"]
         == digest(PARENT / "freeze.json") and receipt["scientific_pins"]["audit"] == digest(PARENT / "results/audit.json"),
         "same audited threshold matrix")
    proposals = read(PARENT / "proposals.json")["profiles"]
    files = ("protocol.json", "README.md", "run_periodic.py", "audit_periodic.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return data, proposals, freeze


def threshold_verdict(b, interval, mode):
    lo, hi = interval
    if b < lo or mode < 0:
        return LOWER
    if b > hi or lo == hi == b:
        return UNIFORM
    return OPEN


def mode_status(factor):
    return "growing" if factor < 0 else "decaying" if factor > 0 else "marginal"


def lift(knots):
    return [(t / 2, c) for t, c in knots] + [(1 - t / 2, c) for t, c in reversed(knots[:-1])]


def geometry(knots):
    mean = derivative = Q(0)
    for (a, c), (b, d) in pairwise(knots):
        mean += (b - a) * (d + c) / 2
        derivative += (d - c) ** 2 / (b - a)
    return mean, derivative


def build(data, proposals, marker):
    views = {}
    for source in data["views"]:
        w, mean = Q(source["w"]), Q(source["mean"])
        h = 1 / (mean * (1 - mean)) - 2 * w
        free = tuple(map(Q, source["critical_interval"]))
        need(0 <= free[0] <= free[1] and (free[0] < free[1]) == (source["status"] == COEXISTENCE),
             "known inherited threshold type")
        views[source["view_id"]] = {"mean": mean, "interaction": w, "source_status": source["status"],
                                    "homogeneous_curvature": h, "free_critical_interval": free,
                                    "periodic_critical_interval": [b / 4 for b in free]}
    counts = Counter()
    grid = []
    for source in data["grid"]:
        view = views[source["view_id"]]
        b, h = Q(source["b"]), view["homogeneous_curvature"]
        free_mode, periodic_mode = h + b, h + 4 * b
        free = threshold_verdict(b, view["free_critical_interval"], free_mode)
        periodic = threshold_verdict(b, view["periodic_critical_interval"], periodic_mode)
        grid.append({"case_id": source["case_id"], "view_id": source["view_id"], "b": b,
                     "free_verdict": free, "periodic_verdict": periodic,
                     "free_first_mode": mode_status(free_mode), "periodic_first_mode": mode_status(periodic_mode)})
        counts[f"free_{free}"] += 1
        counts[f"periodic_{periodic}"] += 1
        counts["new_periodic_uniform_unique"] += periodic == UNIFORM and free != UNIFORM
        counts["free_lower_energy_to_periodic_uniform_unique"] += periodic == UNIFORM and free == LOWER
        counts["free_growing_to_periodic_decaying"] += free_mode < 0 < periodic_mode
        counts["periodic_decaying_with_lower_energy_field"] += periodic_mode > 0 and periodic == LOWER

    witnesses = []
    for pair in data["pairs"]:
        base = [(Q(t), Q(c)) for t, c in proposals[pair["views"][0]]["knots"]]
        for i, key in enumerate(pair["views"]):
            free = [(t, c if i == 0 else 1 - c) for t, c in base]
            periodic = lift(free)
            mean, derivative = geometry(periodic)
            need(mean == views[key]["mean"] and derivative == 4 * Q(pair["lower_witness"]["derivative_integral"]),
                 "lift preserves mean and scales the gradient")
            witnesses.append({"view_id": key, "periodic_knots": periodic, "mean": mean,
                              "derivative_integral": derivative,
                              "periodic_lower_stiffness": Q(pair["lower_witness"]["lower"]) / 4})
    return marker | {"views": views, "grid": grid, "witnesses": witnesses, "counts": dict(counts)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    data, proposals, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh periodic equilibrium study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == freeze and digest(FREEZE) == args.freeze_sha256, "pinned periodic method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(data, proposals, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned periodic outcome")
    if args.action == "replay":
        need(study.read_bytes() == encode(build(data, proposals, marker)), "byte-identical periodic replay")
        print(args.study_sha256)
    else:
        from audit_periodic import audit
        sys.stdout.buffer.write(encode(audit(data, proposals, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
