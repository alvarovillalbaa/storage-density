"""Capture the frozen GITT reference-work comparison."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

from split import decompose, from_pulses, paired_gaps, profile


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
DEPTH = HERE.with_name("yuan-gitt-work-depth-v1")
METHOD = ("README.md", "protocol.json", "split.py", "run_split.py", "audit_split.py", "tests/test_split.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
REFERENCES = (("short_30", "short", "v30_mV"), ("long_30", "long", "v30_mV"), ("long_180", "long", "v180_mV"))
COMPONENTS = ("terminal_gap_mV", "rest_reference_gap_mV", "residual_gap_mV")

sys.path.insert(0, str(DEPTH))
import run_depth as depth_study
from run_depth import ARCHIVE, BRANCHES, CAMPAIGNS, claim, digest, encode, need, read


def accepted(name, pin):
    text = OWNER / "docs/results/2026/11-27" / f"yuan-gitt-{name}-verification.json"
    need(digest(text) == pin, f"pinned {name} receipt")
    receipt = read(text)
    need(receipt["status"] == "PASS" and all(digest(OWNER / path) == sha for path, sha in receipt["files_sha256"].items()),
         f"unchanged {name} evidence")
    return receipt


def bind():
    plan = read(HERE / "protocol.json")
    depth_receipt = accepted("work-depth", plan["parent_depth_receipt_sha256"])
    terminal_receipt = accepted("terminal-work", plan["terminal_receipt_sha256"])
    transfer_receipt = accepted("campaign-transfer", plan["transfer_receipt_sha256"])
    _, terminal, depth_freeze = depth_study.bind()
    depth_pin = depth_receipt["files_sha256"][str((DEPTH / "results/study.json").relative_to(OWNER))]
    combined = depth_study.recorded(depth_study.admit(depth_freeze, depth_receipt["freeze_sha256"]), depth_pin)
    transfer = read(OWNER / "successors/yuan-gitt-campaign-transfer-v1/results/study.json")
    need(transfer["freeze_sha256"] == transfer_receipt["freeze_sha256"]
         and terminal["freeze_sha256"] == terminal_receipt["freeze_sha256"]
         and combined["archive_sha256"] == terminal["archive_sha256"] == transfer["archive_sha256"]
         and set(combined["pairs"]) == set(terminal["pairs"]) == set(transfer["pairs"]),
         "same sealed records and complete type cohort")
    freeze = {"study": plan["study"], "archive_sha256": combined["archive_sha256"],
              "parent_depth_receipt_sha256": plan["parent_depth_receipt_sha256"],
              "terminal_receipt_sha256": plan["terminal_receipt_sha256"],
              "transfer_receipt_sha256": plan["transfer_receipt_sha256"],
              "files_sha256": {p: digest(HERE / p) for p in METHOD}}
    return plan, transfer, terminal, combined, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned reference work split")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    need(read(OUT / "first-attempt.json") == marker, "exclusive reference split capture")
    need(digest(path) == pin, "externally pinned reference split outcome")
    return read(path)


def curves(transfer, prior):
    for name in CAMPAIGNS:
        reference = transfer[name]
        terminal = prior["runs"][name]
        need(reference["member"] == terminal["member"] and reference["rows"] == terminal["rows"],
             "same archive member and source row count")
        for branch in BRANCHES:
            for rest, pulse in zip(reference["curves"][branch], terminal["pulses"][branch], strict=True):
                need(rest["capacity_row"] == pulse["end_row"]
                     and Q(rest["pulse_charge_mAh"]) == Q(pulse["capacity_Ah"]) * 1000
                     and rest["voltage_rows"]["1800"] == pulse["end_row"] + 1801
                     and (name == "short" or rest["voltage_rows"]["10800"] == pulse["end_row"] + 10801),
                     "rest follows matching pulse and capacity")
    matched = []
    for _, name, key in REFERENCES:
        result = []
        for branch in BRANCHES:
            pulses = transfer[name]["curves"][branch]
            ordered = list(reversed(pulses)) if branch == "charge" else pulses
            result.append(from_pulses([Q(pulse["pulse_charge_mAh"]) for pulse in ordered],
                                      [Q(pulse[key]) for pulse in ordered]))
        matched.append(result)
    return matched


def compute(plan, transfer, terminal, parent, pin):
    pairs = {}
    for label, source in terminal["pairs"].items():
        parent_row = parent["pairs"][label]
        reference = curves(transfer["pairs"][label], source)
        limit = Q(source["common_mAh"])
        supports = {depth for arm in reference for line in arm for depth in line.depth if depth <= limit}
        need(limit == Q(parent_row["common_mAh"]) == min(line.depth[-1] for arm in reference for line in arm),
             "same common capacity hull")
        points = {q: paired_gaps([[line.at(q) for line in arm] for arm in reference])
                  for q in sorted(supports | {limit})}
        keys = next(iter(points.values()))
        profiles = {name: profile([(q, gap[name]) for q, gap in points.items()]) for name in keys}
        windows = {}
        for label_depth in plan["depths"]:
            q = limit * Q(label_depth)
            terminal_work = [source["runs"][run]["equal_charge_windows"][label_depth] for run in CAMPAIGNS]
            need(all(Q(window["matched_mAh"]) == q for window in terminal_work), "same matched work depths")
            parts = {ref: decompose(q, [Q(terminal_work[i][f"{d}_mWh"]) for d in BRANCHES],
                                    [curve.at(q) for curve in reference[j]])
                     for j, (ref, i) in enumerate((("short_30", 0), ("long_30", 1), ("long_180", 1)))}
            need(parts["short_30"]["terminal_gap_mV"] == Q(terminal_work[0]["mean_voltage_gap_mV"])
                 and parts["long_30"]["terminal_gap_mV"] == parts["long_180"]["terminal_gap_mV"]
                 == Q(terminal_work[1]["mean_voltage_gap_mV"]), "exact inherited terminal work window")
            contrasts = {
                key: {term: parts["short_30"][term] - parts[other][term] for term in COMPONENTS}
                for key, other in (("common_30min", "long_30"), ("native_end", "long_180"))
            }
            delta = {term: contrasts["native_end"][term] - contrasts["common_30min"][term] for term in COMPONENTS}
            need(delta["terminal_gap_mV"] == 0 and delta["rest_reference_gap_mV"] == -delta["residual_gap_mV"],
                 "changing the reference preserves the total")
            windows[label_depth] = {"matched_mAh": q, "runs": parts,
                                    "campaign_contrast": contrasts, "native_minus_common_contrast_mV": delta}
        pairs[label] = {"type": source["type"], "common_mAh": limit, "reference_knots": len(points),
                        "continuous_reference_gaps": profiles, "windows": windows}
    return {"study": plan["study"], "freeze_sha256": pin, "archive_sha256": terminal["archive_sha256"], "pairs": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    *bound, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh reference work split")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = compute(*bound, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical reference work split")
    print(digest(path))


if __name__ == "__main__":
    main()
