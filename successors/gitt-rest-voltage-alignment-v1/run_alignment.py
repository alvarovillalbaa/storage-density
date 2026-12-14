"""Freeze and replay the independent finite-rest voltage alignment."""

import argparse
import csv
from fractions import Fraction as Q
import gzip
from itertools import groupby, pairwise
from pathlib import Path
import sys

from alignment import graph, solve

HERE = Path(__file__).resolve().parent
WIDTH = HERE.with_name("gitt-current-width-v1")
sys.path.insert(0, str(WIDTH))
import run_width as parent
from run_width import OWNER, claim, digest, encode, need, read
from run_pool import TAPE

FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
RECEIPT_PATHS = {"current_width": "docs/results/2026/11-27/gitt-current-width-verification.json",
                 "joint_current": "docs/results/2026/11-27/gitt-joint-current-verification.json"}
METHOD = ("README.md", "protocol.json", "alignment.py", "run_alignment.py",
          "audit_alignment.py", "tests/test_alignment.py")
FIELDS = ["rest_label_minutes", "source_row", "time_s_hex", "current_A_hex", "voltage_V_hex"]


def bind():
    plan = read(HERE / "protocol.json")
    receipts = {}
    for role, name in RECEIPT_PATHS.items():
        path = OWNER / name
        need(digest(path) == plan[role + "_receipt_sha256"], f"pinned {role} evidence")
        receipt = read(path)
        need(receipt["status"] == "PASS", f"accepted {role}")
        for file, pin in receipt["files_sha256"].items():
            need(digest(OWNER / file) == pin, f"unchanged {role} artifact")
        receipts[role] = receipt
    old, scope, pool_spec, upstream, pool, _, _, joint, meta = parent.bind()
    pin = receipts["current_width"]["freeze_sha256"]
    mark = parent.admit(meta, pin)
    previous = parent.recorded(mark, receipts["current_width"]["files_sha256"][
        str((WIDTH / "results/study.json").relative_to(OWNER))
    ])
    need(previous["study"] == old["study"] and old["parent_receipt_sha256"] == plan["joint_current_receipt_sha256"]
         and joint["study"] == receipts["joint_current"]["study"], "matched voltage and slope lineage")
    freeze = {"study": plan["study"], "before_first_rest_voltage_alignment": True,
              "parent_receipts_sha256": {r: plan[r + "_receipt_sha256"] for r in receipts},
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, scope, pool_spec, upstream["pulse"], pool, joint, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned rest-voltage method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    need(read(OUT / "first-attempt.json") == marker, "original rest-voltage attempt")
    need(digest(path) == pin, "externally pinned rest-voltage outcome")
    return read(path)


def choose(rows, pulse, stop, limit, delays):
    first = next((i for i in range(pulse["source_last"] + 1, stop) if abs(rows[i][1]) <= limit), None)
    if first is None:
        return [(delay, None, None) for delay in delays]
    end = next((i for i in range(first, stop) if abs(rows[i][1]) > limit), stop)
    return [(d, first, next((i for i in range(first, end) if rows[i][0] >= rows[first][0] + d), None))
            for d in delays]


def landmarks(plan, pulse_set, numbers):
    def binary(token):
        return Q(float.fromhex(token))

    outputs, refused = [], []
    limit, delays = Q(plan["rest_abs_current_ceiling_A"]), plan["delays_seconds"]
    with gzip.open(OWNER / TAPE, "rt", encoding="ascii", newline="") as stream:
        reader = csv.DictReader(stream)
        need(reader.fieldnames == FIELDS, "literal electrical tape schema")
        for text, table in groupby(reader, key=lambda row: row["rest_label_minutes"]):
            label = int(text)
            rows = []
            for index, row in enumerate(table):
                need(int(row["source_row"]) == index, "literal source indices")
                rows.append((binary(row["time_s_hex"]), -binary(row["current_A_hex"]), 1000 * binary(row["voltage_V_hex"])))
            need(len(rows) == numbers[text] and rows[0][0] == 0, "same file origin and length")
            path = [(Q(0), Q(0))]
            for (t0, a, _), (t1, b, _) in pairwise(rows):
                need(t1 > t0, "literal chronological clocks")
                lo, hi = path[-1]
                dt = (t1 - t0) * Q(5, 18)
                path.append((lo + dt * min(a, b), hi + dt * max(a, b)))
            pulses = [p for p in pulse_set["pulses"] if p["rest_label_min"] == label]
            next_starts = [p["source_first"] for p in pulses[1:]] + [len(rows)]
            for pulse, stop in zip(pulses, next_starts, strict=True):
                need(all(rows[i][1] >= Q(1, 2) for i in (pulse["source_first"], pulse["source_last"])),
                     "preserved active core")
                for delay, first, chosen in choose(rows, pulse, stop, limit, delays):
                    identity = {"label_min": label, "pulse": pulse["pulse"], "delay_s": delay, "rest_row": first}
                    if chosen is None:
                        refused.append(identity)
                    else:
                        t, _, volts = rows[chosen]
                        outputs.append(identity | {"row": chosen, "time_s": t, "elapsed_rest_s": t - rows[first][0],
                                                   "voltage_mV": volts, "integrated_mAh": path[chosen]})
    return sorted(outputs, key=lambda item: (item["label_min"], item["row"], item["delay_s"])), refused


def compare_slope(cases, joint):
    finite = [(Q(card["offset_span_mAh"][1]), Q(error), card["offset_span_mAh"])
              for error, modes in cases["joint_delays"].items()
              for card in (modes["finite_droop"],) if card["status"] == "feasible"]
    necessary = {family: Q(card["directed"]["outer"]["minimum_offset_span_mAh"])
                 for family, card in joint["models"]["local_rate_cap"].items()}
    if not finite:
        return {"voltage_fit": None, "slope_necessary_lower_spans_mAh": necessary}
    upper, error, span = min(finite)
    return {"voltage_fit": {"halfwidth_mV": error, "span_mAh": span},
            "slope_necessary_lower_spans_mAh": necessary,
            "excluded_local_cap_reference_families": sorted(f for f, a in necessary.items() if a > upper)}


def calculate(plan, scope, pulse_set, pool, joint, pin):
    labels = scope["labels_minutes"]
    samples, refused = landmarks(plan, pulse_set, pool["samples_by_record"])
    selected = {str(d): [r for r in samples if r["delay_s"] == d] for d in plan["delays_seconds"]}
    selected["joint_delays"] = samples
    need(len(samples) + len(refused) == len(pulse_set["pulses"]) * len(plan["delays_seconds"])
         and sorted({r["label_min"] for r in samples}) == labels, "complete landmark accounting")
    cases = {}
    for role, readings in selected.items():
        limits = {}
        for budget in plan["voltage_error_halfwidth_mV"]:
            by_model = {}
            for model in plan["model_roles"]:
                droop = Q(plan["finite_maximum_droop_mV_per_mAh"]) if model == "finite_droop" else None
                links = graph(labels, readings, Q(budget), droop)
                by_model[model] = solve(links, len(readings) + len(labels), len(labels))
            limits[budget] = by_model
        cases[role] = limits
    return {"study": plan["study"], "freeze_sha256": pin, "labels_minutes": labels,
            "samples": samples, "unavailable_landmarks": refused, "cases": cases,
            "local_cap_reference_comparison": compare_slope(cases, joint)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, scope, _, pulse_set, pool, joint, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh voltage alignment version")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    outcome = calculate(plan, scope, pulse_set, pool, joint, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, outcome)
    else:
        need(path.read_bytes() == encode(outcome), "byte-identical rest-voltage alignment replay")
    print(digest(path))


if __name__ == "__main__":
    main()
