"""Bind the archived nominal-current traces and replay affine envelopes."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

from envelope import summarize

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("m50-rate-transfer-v1")
sys.path.insert(0, str(PARENT))
import run as parent
from run import digest, load, require
import json

RECEIPT = OWNER / "docs/results/2026/11-25/m50-rate-transfer-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "envelope.py", "run_envelope.py", "audit_envelope.py", "tests/test_envelope.py")


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False) + "\n").encode()


def claim(path, value):
    with path.open("xb") as output:
        output.write(encode(value))


def bind():
    plan = load(HERE / "protocol.json")
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned M50 current-transfer receipt")
    accepted = load(RECEIPT)
    require(accepted["status"] == "PASS" and all(digest(OWNER / p) == pin for p, pin in accepted["sha256"].items()),
            "unchanged M50 rate-transfer evidence")
    ancestor = load(PARENT / "freeze.json")
    require(all(digest(PARENT / p) == h for p, h in ancestor["files_sha256"].items()), "same charge reconstruction")
    old = load(PARENT / "protocol.json")
    source = parent.upstream(old)
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "old_profile_freeze_sha256": digest(PARENT / "freeze.json"),
              "files_sha256": {p: digest(HERE / p) for p in FILES}}
    return plan, old, source, freeze


def admit(freeze, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == freeze, "externally pinned affine-current method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(load(OUT / "first-attempt.json") == marker and digest(path) == pin, "externally pinned affine-current result")
    return load(path)


def common_window(profiles, end_aligned):
    limit = min(p.charge[-1] for p in profiles)
    axes = [tuple(p.charge[-1] - q for q in p.charge) if end_aligned else p.charge for p in profiles]
    grid = sorted({Q(0), limit, *(q for axis in axes for q in axis if q < limit)})
    return [(q, tuple(p.at(p.charge[-1] - q if end_aligned else q) for p in profiles)) for q in grid]


def calculate(plan, old, source, marker):
    archive, details = parent.profiles(old, *source)
    tolerances = {label: Q(label) for label in plan["diagnostic_tolerances_V"]}
    rates = tuple(sorted(map(Q, old["step_by_ampere"])))
    cells = {}
    for cell, curves in archive.items():
        profiles = [curves[rate] for rate in rates]
        cells[cell] = {role: summarize(common_window(profiles, role == "end"), rates, tolerances)
                       for role in ("start", "end")}
    require(len(cells) == 3 and len(rates) == 4 and len(details) == 12, "inherited roster")
    return {"study": marker["study"], "freeze_sha256": marker["freeze_sha256"], "nominal_rates_A": rates,
            "source_traces": details, "cells": cells}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, freeze = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh affine-current study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = calculate(*inputs, marker)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        require(path.read_bytes() == encode(result), "byte-identical affine-current replay")
    print(digest(path))


if __name__ == "__main__":
    main()
