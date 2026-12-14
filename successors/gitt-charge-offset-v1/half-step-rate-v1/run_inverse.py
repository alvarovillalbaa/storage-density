"""Freeze and replay the exact rate inversion at the half-step span."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import run_charge as parent
from run_charge import claim, digest, encode, need, read
from offsets import slope_witness
from reciprocal import maximize

METHOD = ("README.md", "protocol.json", "reciprocal.py", "run_inverse.py", "audit_inverse.py", "tests/test_inverse.py")
FREEZE = HERE / "freeze.json"
ATTEMPT = HERE / "results/first-attempt.json"
STUDY = HERE / "results/study.json"


def bind():
    plan = read(HERE / "protocol.json")
    scope, old, upstream, pool, metadata = parent.bind()
    marker = parent.admit(scope, metadata, plan["parent_freeze_sha256"])
    previous = parent.recorded(marker, plan["parent_study_sha256"])
    result = {"study": plan["study"], "before_first_half_step_inverse": True,
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, scope, old, upstream, pool, previous, result


def samples(scope, upstream, pool):
    rows = sorted((r for r in upstream["slope"]["rows"] if r["budget_V"] == scope["budget_V"]),
                  key=lambda r: (r["rest_label_minutes"], r["pulse"]))
    charges = {a["pulse"]: a["by_label_Ah"] for a in pool["charge_at_pulse_start"]}
    need(len(rows) == 39, "all registered fitted windows")
    return rows, charges


def calculate(plan, scope, upstream, pool, previous, pin):
    span = Q(scope["threshold_span_mAh"])
    labels = scope["labels_minutes"]
    rows, charges = samples(scope, upstream, pool)
    arms = {}
    for policy, families in previous["models"].items():
        arms[policy] = {}
        for family, old in families.items():
            inner, outer = parent.prepare(rows, charges, labels, policy, family)
            reference = Q(old["reference_rate"])
            models = {}
            for role, table in (("intersample_outer", outer), ("trapezoid_outer", outer), ("trapezoid_inner", inner)):
                uncertain = role == "intersample_outer"
                outcome = maximize(table, uncertain, span, len(labels))
                outcome["reference_multiple"] = outcome["minimum_rate"] / reference
                if not uncertain:
                    outcome["voltage_slopes_uV_per_sqrt_s"] = slope_witness(
                        table, outcome["offsets_mAh"], outcome["minimum_rate"])
                for point in old["multiples"].values():
                    need((outcome["minimum_rate"] <= Q(point["rate_limit"])) ==
                         (Q(point["models"][role]["span_mAh"]) <= span), "registered multiplier parity")
                models[role] = outcome
            lo, mid, hi = (models[tag]["minimum_rate"] for tag in ("intersample_outer", "trapezoid_outer", "trapezoid_inner"))
            need(lo <= mid <= hi, "intersample and directed rate containment")
            arms[policy][family] = models
    return {"study": plan["study"], "freeze_sha256": pin, "maximum_offset_span_mAh": span, "models": arms}


def admit(plan, metadata, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == metadata, "pinned rate inverse")
    return {"study": plan["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(ATTEMPT) == marker, "rate inverse attempt marker")
    need(digest(STUDY) == pin, "pinned rate inverse study")
    return read(STUDY)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, scope, _, upstream, pool, previous, meta = bind()
    if args.action == "seal":
        need(not ATTEMPT.exists(), "version already attempted")
        claim(FREEZE, meta)
        print(digest(FREEZE))
        return
    marker = admit(plan, meta, args.freeze_sha256)
    if args.action == "capture":
        ATTEMPT.parent.mkdir()
        claim(ATTEMPT, marker)
        claim(STUDY, calculate(plan, scope, upstream, pool, previous, args.freeze_sha256))
    else:
        recorded(marker, args.study_sha256)
        need(STUDY.read_bytes() == encode(calculate(plan, scope, upstream, pool, previous, args.freeze_sha256)),
             "byte-identical half-step inverse replay")
    print(digest(STUDY))


if __name__ == "__main__":
    main()
