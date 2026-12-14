"""Capture and replay Hakadi pulse-to-sustained discharge transfer."""

from fractions import Fraction as Q
import gzip
from hashlib import sha1, sha256
from itertools import product
from pathlib import Path
import sys

from enclosure import Range, brackets, interp
from pulse import CHARGE, parse, static_profile, summarize

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
RECEIPT = OWNER / "docs/results/2026/11-28/hakadi-initial-charge-verification.json"
METHOD = ("README.md", "acquisition-plan.json", "protocol.json", "cell-1-hppc.csv.gz", "cell-2-hppc.csv.gz",
          "pulse.py", "enclosure.py", "run_pulse.py", "audit_pulse.py", "tests/test_pulse.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(HERE.with_name("hakadi-initial-charge-v1")))
import run_alignment as previous
from run_alignment import arguments, claim, digest, encoded, load, prior, require


def bind():
    plan, manifest = (load(HERE / p) for p in ("protocol.json", "acquisition-plan.json"))
    require(digest(RECEIPT) == plan["static_parent_receipt_sha256"], "pinned static trace lineage")
    receipt = load(RECEIPT)
    pins = receipt["files_sha256"]
    require(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in pins.items()),
            "unchanged prior static measurement artifacts")
    _, _, source, roles, _, _ = previous.bind()
    static = load(prior.HERE / "source.json")
    require(static["commit"] == manifest["commit"] and static["source"] == manifest["source"] and
            static["license"] == manifest["license"] and source["cell_ids"] == [x["cell"] for x in manifest["files"]]
            and source["label_rates_C"] == [1, 2], "exact source cell roles and release identity")
    archives = {}
    for card in manifest["files"]:
        specimen = card["cell"]
        payload = gzip.decompress((HERE / f"cell-{specimen}-hppc.csv.gz").read_bytes())
        blob = f"blob {len(payload)}\0".encode() + payload
        require(len(payload) == card["bytes"] and sha1(blob).hexdigest() == card["git_blob_sha1"] and
                sha256(payload).hexdigest() == plan["pulse_source_sha256"][str(specimen)],
                "exact published HPPC body")
        archives[specimen] = payload
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["static_parent_receipt_sha256"],
              "pulse_source_sha256": plan["pulse_source_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return (plan, archives, source, roles), freeze


def study(context, marker):
    plan, archives, source, roles = context
    samples = prior.points(source, roles)
    traces = {(r["cell"], r["label_rate_C"]): static_profile(samples[r["name"]]) for r in roles}
    anchors = tuple(map(Q, plan["charge_anchors_Ah"]))
    radius = Q(plan["alignment_radius_Ah"])
    tol = Q(plan["uniform_residual_width_target_V"])
    cells = {}
    for cell, payload in archives.items():
        rows = parse(payload)
        pulse_table = summarize(rows, plan)
        slow, fast = traces[cell, 1], traces[cell, 2]
        require(all(t[0][0] <= (anchors[0] - radius)*CHARGE and (anchors[-1] + radius)*CHARGE <= t[0][-1]
                    for t in (slow, fast)), "entire translation support on both static traces")
        fits = {}
        for rule, window in product(plan["pulse_charge_models"], plan["pulse_response_windows"]):
            q = [r["charge_Ah"][rule] for r in pulse_table]
            ratios = [r["response"][window]["resistance_ohm"] for r in pulse_table]
            require(q[0] <= anchors[0] < anchors[-1] <= q[-1], "no pulse-response extrapolation")
            resistances = [interp(q, ratios, key) for key in anchors]
            projections = []
            for charge, ratio in zip(anchors, resistances, strict=True):
                domain = ((charge - radius)*CHARGE, (charge + radius)*CHARGE)
                projections.append((charge*CHARGE, Range(slow, ratio, domain), Range(fast, ratio, domain)))
            by_alignment = {m: brackets(projections, m, radius, tol, plan["maximum_box_splits"])
                            for m in plan["alignment_models"]}
            fits[f"{rule}:{window}"] = {"anchor_response_ohm": resistances, "fits": by_alignment}
        cells[str(cell)] = {"source_rows": len(rows), "pulse_windows": pulse_table, "transfer": fits}
    return marker | {"status": "PASS", "charge_anchors_Ah": anchors, "alignment_radius_Ah": radius,
                     "comparison_residual_V": Q(plan["comparison_residual_V"]), "cells": cells}


def admit(method, pin):
    require(digest(FREEZE) == pin and load(FREEZE) == method, "externally pinned pulse method")
    return {"study": method["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    require(digest(path) == pin and load(OUT / "first-attempt.json") == marker, "pinned pulse transfer result")
    return load(path)


if __name__ == "__main__":
    args = arguments()
    context, method = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh pulse transfer study")
        claim(FREEZE, method)
        print(digest(FREEZE))
    else:
        marker = admit(method, args.freeze_sha256)
        if args.action == "capture":
            OUT.mkdir()
            claim(OUT / "first-attempt.json", marker)
            claim(OUT / "study.json", study(context, marker))
        else:
            result = recorded(marker, args.study_sha256)
            require(encoded(result) == encoded(study(context, marker)), "byte-identical HPPC transfer capture")
        print(digest(OUT / "study.json"))
