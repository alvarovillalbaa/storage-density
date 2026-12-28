"""Freeze and replay M50 transfer across the full admissible curve family."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.with_name("m50-fixed-curve-transfer-v1")
sys.path.insert(0, str(PARENT))
import run_fixed as parent
from run_fixed import OWNER, claim, digest, encode, need, read
from admissible import feasible_charge, minimum, range_gap

RECEIPT = OWNER / "docs/results/2026/11-27/m50-fixed-curve-transfer-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "admissible.py", "run_admissible.py", "audit_admissible.py", "tests/test_admissible.py")


def bind():
    protocol = read(HERE / "protocol.json")
    pin = protocol["parent_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned fixed-curve verification")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
         "verified fixed-curve capture and evidence")
    ancestor, old, source, rate, span, reference, baseline, parent_freeze = parent.bind()
    marker = parent.admit(parent_freeze, receipt["freeze_sha256"])
    relative = str((PARENT / "results/study.json").relative_to(OWNER))
    earlier = parent.recorded(marker, receipt["files_sha256"][relative])
    need(earlier["study"] == ancestor["study"] == receipt["study"] and old["cells"] == protocol["cells"],
         "same source and cell roster")
    freeze = {"study": protocol["study"], "before_first_admissible_family": True,
              "parent_receipt_sha256": pin, "parent_study_sha256": receipt["files_sha256"][relative],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return protocol, old, source, rate, span, reference, baseline, earlier, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned admissible-curves method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(OUT / "first-attempt.json") == marker, "original admissible-curves attempt")
    path = OUT / "study.json"
    need(digest(path) == pin, "externally pinned admissible-curves outcome")
    return read(path)


def curve_witness(result, records, train, rate, train_eps, test_eps):
    if result["status"] != "feasible":
        return result
    coords = {name: values["charge_mAh"] for name, values in result["placements"].items()}
    knots = sorted(set(coords.values()))
    result["voltage_knots_mV"] = {
        str(delay): [[q, max(v[delay] - (train_eps if name in train else test_eps)
                             - rate * max(q - coords[name], 0) for name, (_, v) in records.items())]
                     for q in knots]
        for delay in next(iter(records.values()))[1]}
    return result


def calculate(protocol, old, source, rate, span, reference, baseline, earlier, pin):
    readings = parent.parent.intake(old, source)
    need(encode(readings) == encode(baseline["samples"]), "same original source rows")
    records = {}
    for row in readings:
        q = tuple(row["integrated_mAh"])
        old_q, volts = records.setdefault(row["label_min"], (q, {}))
        need(q == old_q, "both zero-current delays share a charge")
        volts[row["delay_s"]] = row["voltage_mV"]
    maximum, tolerance = (Q(protocol[k]) for k in ("maximum_halfwidth_mV", "bracket_width_mV"))
    folds = {}
    for cell in protocol["cells"]:
        previous = earlier["folds"][cell]
        train = previous["training_labels"]
        test = [name for name in records if name.split("/")[0] == cell]
        need(len(train) == 8 and len(test) == 4 and set(train).isdisjoint(test)
             and set(train + test) == set(records), "complete disjoint cell fold")
        charge = [max(map(Q, col)) for col in zip(*previous["training_fit"]["upper_fit"]["origin_potentials_mAh"], strict=True)]
        need(len(charge) == 3 * len(train), "two charge landmarks plus the origin per training discharge")
        fixed = {}
        for i, name in enumerate(train):
            first, second = charge[len(train)+2*i:len(train)+2*i+2]
            need(first == second and charge[i] == Q(previous["fixed_origins_mAh"][name]), "pinned canonical charge alignment")
            fixed[name] = charge[i], first
        left, train_min = map(Q, previous["training_fit"]["halfwidth_mV"])
        need(left == train_min, "inherited exact training minimum")
        gap = range_gap(records, train, test)
        placements = {"fixed_training_coordinates": fixed, "all_training_coordinates": {}}
        need(list(placements) == protocol["placement_arms"], "registered placement comparisons")
        arms = {}
        for name, coordinates in placements.items():
            def fit(train_eps, test_eps):
                return feasible_charge(records, train, test, span, rate, train_eps, test_eps, coordinates)

            min_test = minimum(lambda e: fit(train_min, e), max(Q(0), gap - train_min), maximum, tolerance)
            if min_test["status"] == "feasible":
                curve_witness(min_test, records, train, rate, train_min, min_test["halfwidth_mV"][1])
            min_cal = minimum(lambda e: fit(e, reference), max(train_min, gap - reference), maximum, tolerance)
            if min_cal["status"] == "feasible":
                curve_witness(min_cal, records, train, rate, min_cal["halfwidth_mV"][1], reference)
            arms[name] = {"minimum_test_halfwidth": min_test, "minimum_training_halfwidth_at_gitt_reference": min_cal,
                          "fit_at_unrelaxed_training_and_gitt_reference": fit(train_min, reference) is not None}
        folds[cell] = {"training_origin_and_charge_mAh": fixed, "prior_training_minimum_mV": train_min,
                       "training_to_test_range_gap_mV": gap, "arms": arms}
    return {"study": protocol["study"], "freeze_sha256": pin, "landmarks": len(readings),
            "gitt_voltage_halfwidth_mV": reference, "starting_span_mAh": span,
            "maximum_droop_mV_per_mAh": rate, "folds": folds}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    *inputs, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh admissible-curve version")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = calculate(*inputs, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical admissible-curves replay")
    print(digest(path))


if __name__ == "__main__":
    main()
