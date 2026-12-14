"""Seal, capture and replay shifted-window limits on logged terminal work."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys
from zipfile import ZipFile

from windows import adjusted_work, longest_window, ordinate

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-work-depth-v1")
sys.path.insert(0, str(PARENT))
import run_depth as parent
from run_depth import ARCHIVE, CAMPAIGNS, UNIT, claim, digest, encode, need, read

RECEIPT = OWNER / "docs/results/2026/11-27/yuan-gitt-work-depth-verification.json"
METHOD = ("README.md", "protocol.json", "windows.py", "run_windows.py", "audit_windows.py", "tests/test_windows.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned depth receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / name) == h for name, h in receipt["files_sha256"].items()),
         "unchanged depth artifacts")
    _, earlier, parent_freeze = parent.bind()
    parent_marker = parent.admit(parent_freeze, receipt["freeze_sha256"])
    parent_pin = receipt["files_sha256"][str((PARENT / "results/study.json").relative_to(OWNER))]
    saved = parent.recorded(parent_marker, parent_pin)
    need(saved["archive_sha256"] == earlier["archive_sha256"] == digest(ARCHIVE), "pinned archive")
    need(plan["branch_bias_mV"] == saved["bias_mV_per_branch"], "inherited bias scenario")
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": parent_pin, "archive_sha256": saved["archive_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, earlier, saved, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned window method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    need(read(OUT / "first-attempt.json") == marker, "original window capture")
    need(digest(path) == pin, "externally pinned window outcome")
    return read(path)


def iter_profiles(earlier, *, intake=parent.read_run, point_scan=parent.scan):
    with ZipFile(ARCHIVE) as archive:
        for label, pair in earlier["pairs"].items():
            anchors = parent.anchors(pair)
            need(all(q.denominator == 1 for q in anchors), "exact anchor ticks")
            for index, campaign in enumerate(CAMPAIGNS):
                branches, rows, samples = intake(archive, pair["runs"][campaign])
                known = {int(q): work[2 * index:2 * index + 2] for q, work in anchors.items()}
                points = []
                compared = 0
                for q, (charge, discharge) in point_scan(branches, known):
                    if q in known:
                        need((charge, discharge) == known[q], "unchanged anchor work")
                        compared += 1
                    points.append((q, charge - discharge))
                need(compared == len(known) == 4, "all four run anchors")
                yield label, campaign, points, rows, samples


def window_record(points, limit_mV):
    a, b = longest_window(adjusted_work(points, limit_mV))
    return {"limit_mV": limit_mV, "longest_window_mAh": (b - a) * Q(1000, UNIT),
            "witness_mAh": [x * Q(1000, UNIT) for x in (a, b)] if b > a else None,
            "witness_mean_gap_mV": 1000 * Q(ordinate(points, b) - ordinate(points, a), b - a) if b > a else None}


def evaluate(plan, earlier, saved, freeze_pin):
    pairs = {}
    source_rows = pulse_samples = 0
    for label, campaign, points, rows, samples in iter_profiles(earlier):
        source_rows += rows
        pulse_samples += samples
        prior = saved["pairs"][label]
        end, last = points[-1]
        need(Q(1000 * end, UNIT) == Q(prior["common_mAh"])
             and Q(1000 * last, end) == Q(prior["gaps"][campaign]["full_depth_gap_mV"]),
             "inherited common support and full-depth gap")
        runs = pairs.setdefault(label, {"type": prior["type"], "common_mAh": prior["common_mAh"], "runs": {}})["runs"]
        runs[campaign] = {"knots": len(points), "nominal": window_record(points, 0),
                          "fixed_bias": window_record(points, 2 * plan["branch_bias_mV"])}
    need(source_rows == saved["archival_records_checked"] and pulse_samples == saved["pulse_samples_checked"],
         "complete archive and pulse sample counts")
    return {"study": plan["study"], "freeze_sha256": freeze_pin, "archive_sha256": earlier["archive_sha256"],
            "source_rows": source_rows, "pulse_samples": pulse_samples, "pairs": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, earlier, saved, freeze = bind()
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
    result = evaluate(plan, earlier, saved, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical window replay")
    print(digest(path))


if __name__ == "__main__":
    main()
