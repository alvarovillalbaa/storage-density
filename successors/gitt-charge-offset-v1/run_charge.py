"""Freeze and replay charge-indexed pooling of selected GITT slopes."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

from offsets import Observation, forbidden, least_span, required_rate, slope_witness

HERE = Path(__file__).resolve().parent
POOL = HERE.parent / "gitt-rest-pooling-v1"
sys.path.insert(0, str(POOL))
import run_pool as parent
from run_pool import OWNER, claim, digest, encode, need, read

RECEIPT = "docs/results/2026/11-27/gitt-rest-pooling-verification.json"
METHOD = ("README.md", "protocol.json", "offsets.py", "run_charge.py",
          "audit_charge.py", "tests/test_offsets.py")
FREEZE = HERE / "freeze.json"
ATTEMPT = HERE / "results/first-attempt.json"
STUDY = HERE / "results/study.json"


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    need(digest(OWNER / RECEIPT) == pin, "parent receipt pin")
    card = read(OWNER / RECEIPT)
    old_plan = read(POOL / "protocol.json")
    need(card["study"] == old_plan["study"] and card["status"] == "PASS", "accepted parent")
    need(plan["labels_minutes"] == old_plan["labels_minutes"] and plan["budget_V"] == old_plan["primary_budget_V"],
         "registered rest and residual roles")
    upstream, pins = parent.source(old_plan)
    prefix = POOL.relative_to(OWNER)
    artifacts = {str(prefix / x): card["files_sha256"][str(prefix / x)]
                 for x in ("freeze.json", "results/first-attempt.json", "results/study.json")}
    need(all(digest(OWNER / file) == want for file, want in artifacts.items()), "unchanged pooling artifacts")
    frozen = artifacts[str(prefix / "freeze.json")]
    parent.verify_freeze(old_plan, frozen, pins)
    need(read(parent.MARKER) == parent.marker(frozen), "parent attempt marker")
    result = read(parent.STUDY)
    need(result["freeze_sha256"] == frozen and result["input_files_sha256"] == pins, "parent result lineage")
    inputs = pins | artifacts | {RECEIPT: pin} | {
        str(prefix / path): h for path, h in read(POOL / "freeze.json")["files_sha256"].items()
    }
    meta = {"study": plan["study"], "before_first_charge_offset_pooling": True, "input_files_sha256": inputs,
            "files_sha256": {file: digest(HERE / file) for file in METHOD}}
    return plan, old_plan, upstream, result, meta


def prepare(rows, charges, labels, policy, family):
    inner = []
    outer = []
    for row in rows:
        label = row["rest_label_minutes"]
        file = labels.index(label)
        pulse = row["pulse"]
        widths = tuple(1000 * Q(q) for q in charges[pulse][str(label)])
        group = next(f for f in row["families"] if f["family"] == family)
        projections = parent.slope_box(group["projections"][int(policy == "without_rate_cap")])
        for target, band in zip((inner, outer), projections, strict=True):
            target.append(Observation(file, pulse, widths, tuple(1000000 * v for v in band)))
    return inner, outer


def compare(plan, inner, outer):
    n = len(plan["labels_minutes"])
    threshold = Q(plan["threshold_span_mAh"])
    baseline_by_file = {role: [required_rate([r for r in rows if r.file == file]) for file in range(n)]
                        for role, rows in (("inner", inner), ("outer", outer))}
    need(all(value is not None for cohort in baseline_by_file.values() for value in cohort),
         "within-file charge separation")
    reference = max(baseline_by_file["inner"])
    need(reference > 0, "positive inner reference smoothness")
    result = {}
    for factor in plan["slope_rate_multiples"]:
        rate = reference * Q(factor)
        models = {}
        for key, rows, uncertain in (("intersample_outer", outer, True),
                                     ("trapezoid_outer", outer, False),
                                     ("trapezoid_inner", inner, False)):
            record = least_span(forbidden(rows, rate, uncertain), n)
            if not uncertain:
                record["voltage_slopes_uV_per_sqrt_s"] = slope_witness(rows, record["initial_offsets_mAh"], rate)
            models[key] = record
        lo, mid, hi = (models[key]["span_mAh"] for key in ("intersample_outer", "trapezoid_outer", "trapezoid_inner"))
        need(lo <= mid <= hi, "intersample and directed trapezoid containment")
        status = lambda low: "compatible" if hi <= threshold else ("excluded" if low > threshold else "unresolved")
        result[factor] = {"rate_limit": rate, "models": models,
                          "half_step_decision": {"trapezoid": status(mid), "intersample": status(lo)}}
    return {"within_file_rates": baseline_by_file, "reference_rate": reference,
            "zero_offset_rate": {"inner": required_rate(inner), "outer": required_rate(outer)},
            "multiples": result}


def calculate(plan, data, previous, pin):
    charges = {row["pulse"]: row["by_label_Ah"] for row in previous["charge_at_pulse_start"]}
    rows = sorted((r for r in data["slope"]["rows"] if r["budget_V"] == plan["budget_V"]),
                  key=lambda r: (r["rest_label_minutes"], r["pulse"]))
    identities = [(r["rest_label_minutes"], r["pulse"]) for r in rows]
    need(len(identities) == len(set(identities)) == 39, "all 39 primary windows")
    return {"study": plan["study"], "freeze_sha256": pin, "window_identities": identities,
            "models": {policy: {family: compare(plan, *prepare(rows, charges, plan["labels_minutes"], policy, family))
                                for family in plan["families"]} for policy in plan["policies"]}}


def admit(plan, freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "pinned charge-offset method")
    return {"study": plan["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(ATTEMPT) == marker, "charge-offset first attempt")
    need(digest(STUDY) == pin, "pinned charge-offset study")
    return read(STUDY)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, _, data, previous, freeze = bind()
    if args.action == "seal":
        need(not ATTEMPT.exists(), "version already attempted")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(plan, freeze, args.freeze_sha256)
    if args.action == "capture":
        ATTEMPT.parent.mkdir()
        claim(ATTEMPT, marker)
        claim(STUDY, calculate(plan, data, previous, args.freeze_sha256))
    else:
        recorded(marker, args.study_sha256)
        need(STUDY.read_bytes() == encode(calculate(plan, data, previous, args.freeze_sha256)), "byte-identical charge-offset replay")
    print(digest(STUDY))


if __name__ == "__main__":
    main()
