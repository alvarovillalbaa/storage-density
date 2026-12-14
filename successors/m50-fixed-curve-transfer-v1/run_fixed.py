"""Capture and replay fixed-curve transfer across all three Warwick M50 cells."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.with_name("m50-rest-alignment-v1")
sys.path.insert(0, str(PARENT))
import run_m50 as parent
from run_m50 import OWNER, claim, digest, encode, need, read
from transfer import threshold
from fixed_curve import design_support, fit_offsets, minimum_error, train_knots

RECEIPT = OWNER / "docs/results/2026/11-27/m50-rest-alignment-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "fixed_curve.py", "run_fixed.py", "audit_fixed.py", "tests/test_fixed.py")


def bind():
    protocol = read(HERE / "protocol.json")
    pin = protocol["parent_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned Warwick alignment receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
         "verified archived Warwick landmarks and parent results")
    old, source, rate, span, reference, parent_freeze = parent.bind()
    marker = parent.admit(parent_freeze, receipt["freeze_sha256"])
    relative = str((PARENT / "results/study.json").relative_to(OWNER))
    baseline = parent.recorded(marker, receipt["files_sha256"][relative])
    need(baseline["study"] == old["study"] == receipt["study"] and old["cells"] == protocol["cells"],
         "same source and cell roster")
    freeze = {"study": protocol["study"], "before_first_fixed_curve_transfer": True,
              "parent_receipt_sha256": pin, "parent_study_sha256": receipt["files_sha256"][relative],
              "files_sha256": {p: digest(HERE / p) for p in METHOD}}
    return protocol, old, source, rate, span, reference, baseline, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned fixed-curve method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(OUT / "first-attempt.json") == marker, "original fixed-curve attempt")
    path = OUT / "study.json"
    need(digest(path) == pin, "externally pinned fixed-curve outcome")
    return read(path)


def calculate(protocol, old, source, rate, span, reference, baseline, pin):
    readings = parent.intake(old, source)
    need(encode(readings) == encode(baseline["samples"]), "original source rows recovered exactly")
    results = {}
    for cell in protocol["cells"]:
        cal = [r for r in readings if r["cell"] != cell]
        labels = list(dict.fromkeys(row["label_min"] for row in cal))
        calibration = threshold(labels, cal, rate, span, old, reference)
        lower, eps = calibration["halfwidth_mV"]
        need(lower == eps, "exact training threshold")
        fit = calibration["upper_fit"]
        potential = [max(col) for col in zip(*fit["origin_potentials_mAh"], strict=True)]
        anchors = potential[:len(labels)]
        curves = train_knots(potential[len(labels):], cal, eps, rate)
        test = {}
        for row in readings:
            if row["cell"] != cell:
                continue
            interval = tuple(row["integrated_mAh"])
            current, volts = test.setdefault(row["label_min"], (interval, {}))
            need(current == interval, "both zero-current delays have the same integrated charge")
            volts[row["delay_s"]] = row["voltage_mV"]
        need(len(test) == 4 and all(set(v) == set(curves) for _, v in test.values()), "all held-out discharges and delays")
        support, predictions = design_support(curves, test, anchors, span)
        need(support[0] < support[1], "positive common training support")
        for label, pred in predictions.items():
            pred["marginal_readings_within_band"] = {delay: a <= test[label][1][int(delay)] <= b
                                                     for delay, (a, b) in pred["voltage_bands_mV"].items()}
        result = minimum_error(curves, test, anchors, span, Q(protocol["maximum_test_error_mV"]),
                               Q(protocol["test_bracket_width_mV"]))
        results[cell] = {"training_labels": labels, "training_fit": calibration,
                         "fixed_origins_mAh": dict(zip(labels, anchors, strict=True)), "fixed_curves": curves,
                         "shared_charge_support_mAh": support, "unconditioned_marginal_predictions": predictions,
                         "conditional_joint_fit": result,
                         "compatible_at_inherited_gitt_voltage_halfwidth": fit_offsets(curves, test, anchors, span, reference) is not None}
    return {"study": protocol["study"], "freeze_sha256": pin, "cells": protocol["cells"],
            "archived_landmarks": len(readings), "gitt_tolerance_mV": reference,
            "gitt_finite_span_mAh": span, "maximum_droop_mV_per_mAh": rate, "folds": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    *inputs, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh fixed-curve version")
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
        need(path.read_bytes() == encode(result), "byte-identical fixed-curve replay")
    print(digest(path))


if __name__ == "__main__":
    main()
