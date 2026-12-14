"""Replay the frozen temperature correction over a continuous cutoff band."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("m50-temperature-transfer-v1")
sys.path.insert(0, str(PARENT))
import run_transfer as parent
from run_transfer import COVARIATES, claim, digest, encode, load, require, thermal_profiles
from voltage_profile import Profile, knots
from cutoff_band import analyze

FILES = ("README.md", "protocol.json", "cutoff_band.py", "run_cutoff.py", "audit_cutoff.py", "tests/test_cutoff_band.py")
RECEIPT = OWNER / "docs/results/2026/11-28/m50-temperature-transfer-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned transfer receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
            "all original temperature-transfer files agree")
    inputs, old = parent.bind()
    parent_pin = receipt["study_sha256"]
    previous = parent.recorded(parent.admit(old, receipt["freeze_sha256"]), parent_pin)
    cutoffs = tuple(map(Q, plan["landmark_cutoffs_V"]))
    bounds = tuple(map(Q, plan["cutoff_band_V"]))
    rates = inputs[-1]
    require(bounds == (Q(3), Q(16, 5)) and cutoffs == (bounds[0], Q(31, 10), bounds[1])
            and rates == tuple(map(Q, (plan["anchor_rates_A"][0], *plan["query_rates_A"], plan["anchor_rates_A"][1])))
            and tuple(plan["thermal_channels"]) == COVARIATES and plan["alignment"] == "first_logged_sample"
            and plan["threshold_width_units_per_V"] == 10**12, "registered threshold window, coordinate and sequence")
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": parent_pin, "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return (inputs, previous, bounds, cutoffs, plan["threshold_width_units_per_V"]), freeze


def prediction(traces, rates, query, signal, beta):
    low, high, target = (traces[r] for r in (rates[0], rates[-1], query))
    weight = (query - rates[0]) / (rates[-1] - rates[0])
    horizon = min(low[0].charge[-1], high[0].charge[-1], target[1].charge[-1])
    grid = knots((low[0], high[0], target[1]), horizon)
    base, corrected = [], []

    def temperature(trace, q):
        return trace[1].at(q) if signal == COVARIATES[0] else trace[1].at(q) - trace[2].at(q)

    for q in grid:
        reference = (1 - weight) * low[0].at(q) + weight * high[0].at(q)
        excess = temperature(target, q) - (1 - weight) * temperature(low, q) - weight * temperature(high, q)
        base.append(reference)
        corrected.append(reference + beta * excess)
    return {"observed": target[0], "zero": Profile(grid, tuple(base)), "donor": Profile(grid, tuple(corrected))}


def calculate(bound_inputs, marker):
    inputs, frozen, bounds, landmarks, scale = bound_inputs
    plan, old, source, prior, result, rates = inputs
    traces, crossings = thermal_profiles(old, source, prior, Q(plan["cutoff_V"]))
    require(encode(crossings) == encode(result["first_3V_contacts_Ah"])
            and sorted(traces) == plan["expected_cells"], "same source files and measured contacts")
    cohort = {}
    for cell, paths in sorted(traces.items()):
        cohort[cell] = {}
        for query in rates[1:-1]:
            cohort[cell][str(query)] = {}
            for signal in COVARIATES:
                group = frozen["results"]["start"][signal][cell]
                beta = Q(group["coefficient_V_per_K"]["donor"])
                models = prediction(paths, rates, query, signal, beta)
                require(models["observed"].charge[0] == models["zero"].charge[0] == 0, "origin is first logged sample")
                atlas = analyze(models, bounds, landmarks, scale)
                cohort[cell][str(query)][signal] = {
                    "coefficient_V_per_K": beta, "fit_cells": group["training_cells"],
                    "prediction_horizon_Ah": models["zero"].charge[-1],
                    "measured_horizon_Ah": models["observed"].charge[-1], **atlas,
                }
    return marker | {"cutoff_band_V": bounds, "landmarks_V": landmarks, "width_units_per_V": scale, "cells": cohort}


def admit(freeze, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == freeze, "externally pinned temperature cutoff study")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(load(OUT / "first-attempt.json") == marker and digest(path) == pin, "externally pinned temperature cutoff outcome")
    return load(path)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    bound_inputs, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
        claim(OUT / "study.json", calculate(bound_inputs, marker))
    else:
        prior = recorded(marker, args.study_sha256)
        require(encode(calculate(bound_inputs, marker)) == encode(prior), "byte-identical temperature cutoff replay")
    print(digest(OUT / "study.json"))


if __name__ == "__main__":
    main()
