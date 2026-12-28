"""Seal, capture and replay the continuous matched-charge work comparison."""

import argparse
import csv
from decimal import Decimal
from fractions import Fraction as Q
from io import TextIOWrapper
from itertools import groupby
from pathlib import Path
import sys
from zipfile import ZipFile

from depth import UNIT, depth_knots, oriented, scan_values, summarize

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-terminal-work-v1")
sys.path.insert(0, str(PARENT))
import run_work as parent
from run_work import ARCHIVE, DIRECTIONS, HEADER, claim, digest, encode, need, read

RECEIPT = OWNER / "docs/results/2026/11-27/yuan-gitt-terminal-work-verification.json"
METHOD = ("README.md", "protocol.json", "depth.py", "run_depth.py", "audit_depth.py", "tests/test_depth.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
CAMPAIGNS = ("short", "long")
BRANCHES = ("charge", "discharge")


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned terminal-work receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / name) == h for name, h in receipt["files_sha256"].items()),
         "unchanged terminal-work artifacts")
    _, earlier, parent_freeze = parent.bind()
    ancestor = parent.admit(parent_freeze, receipt["freeze_sha256"])
    study_pin = receipt["files_sha256"][str((PARENT / "results/study.json").relative_to(OWNER))]
    saved = parent.recorded(ancestor, study_pin)
    need(saved["archive_sha256"] == earlier["archive_sha256"] == digest(ARCHIVE), "pinned archive")
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": study_pin, "archive_sha256": saved["archive_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, saved, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned depth method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    need(read(OUT / "first-attempt.json") == marker, "original depth capture")
    need(digest(path) == pin, "externally pinned depth outcome")
    return read(path)


def tick(value):
    numerator, denominator = Decimal(value).as_integer_ratio()
    integer, remainder = divmod(numerator * UNIT, denominator)
    need(remainder == 0, "lossless decimal work and charge ticks")
    return integer


def pulse_indices(run):
    return {p["end_row"]: (d, p) for d in BRANCHES for p in run["pulses"][d]}


def check_pulse(expected, direction, point, seen):
    need(expected[0] == direction and Q(point[0], UNIT) == Q(expected[1]["capacity_Ah"])
         and Q(point[1], UNIT) == Q(expected[1]["energy_Wh"]) and seen <= 20,
         "inherited pulse end and exact clocks")


def read_run(archive, run):
    expected = pulse_indices(run)
    sampled = {d: [(0, 0)] for d in BRANCHES}
    seen = dict.fromkeys(BRANCHES, 0)
    source_rows = samples = 0
    with TextIOWrapper(archive.open(run["member"]), encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        need(tuple(next(rows)) == HEADER, "archived source columns")
        for (step, state), group in groupby(rows, key=lambda r: (r[4], r[1])):
            records = list(group)
            end = int(records[-1][0])
            need(int(records[0][0]) == source_rows + 1 and end == source_rows + len(records),
                 "contiguous source groups")
            source_rows = end
            if state not in DIRECTIONS:
                need(state == "Rest" or (state == "CCCV DChg" and step == "1"), "excluded archive groups")
                continue
            direction = DIRECTIONS[state]
            points = sampled[direction]
            base_q, base_w = points[-1]
            prev_q = prev_w = 0
            for index, row in enumerate(records):
                q, w = tick(row[7]), tick(row[8])
                need(q >= prev_q and w >= prev_w and (q > prev_q or w == prev_w)
                     and (index != 0 or (q, w) == (0, 0)), "monotone pulse-local samples")
                if q != prev_q:
                    points.append((base_q + q, base_w + w))
                prev_q, prev_w = q, w
            seen[direction] += 1
            check_pulse(expected[end], direction, (prev_q, prev_w), seen[direction])
            samples += len(records)
    need(source_rows == run["rows"] and list(seen.values()) == [20, 20], "complete registered run")
    return [oriented(sampled[d], d == "charge") for d in BRANCHES], source_rows, samples


def anchors(pair):
    inherited = pair["runs"]["short"]["equal_charge_windows"]
    return {Q(inherited[f]["matched_mAh"]) * UNIT / 1000:
            tuple(Q(pair["runs"][run]["equal_charge_windows"][f][f"{d}_mWh"]) * UNIT / 1000
                  for run in CAMPAIGNS for d in BRANCHES)
            for f in inherited}


def scan(branches, queries):
    knots = depth_knots(branches, queries)
    return zip(knots, zip(*(scan_values(points, knots) for points in branches), strict=True), strict=True)


def evaluate(plan, earlier, pin, intake=read_run, point_scan=scan):
    pairs = {}
    source_rows = pulse_samples = 0
    with ZipFile(ARCHIVE) as archive:
        for label, pair in earlier["pairs"].items():
            branches = []
            for campaign in CAMPAIGNS:
                curves, rows, samples = intake(archive, pair["runs"][campaign])
                branches.extend(curves)
                source_rows += rows
                pulse_samples += samples
            known = anchors(pair)
            need(all(q.denominator == 1 for q in known), "exact anchor tick coordinates")
            known = {int(q): work for q, work in known.items()}
            need(max(known) == min(points[-1][0] for points in branches), "inherited common charge support")
            pairs[label] = {"type": pair["type"], "common_mAh": pair["common_mAh"],
                            **summarize(point_scan(branches, known), known, plan["bias_mV_per_branch"], encode)}
    return {"study": plan["study"], "freeze_sha256": pin,
            "archive_sha256": earlier["archive_sha256"], "archival_records_checked": source_rows,
            "pulse_samples_checked": pulse_samples, "bias_mV_per_branch": plan["bias_mV_per_branch"],
            "pairs": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, earlier, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = evaluate(plan, earlier, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical depth replay")
    print(digest(path))


if __name__ == "__main__":
    main()
