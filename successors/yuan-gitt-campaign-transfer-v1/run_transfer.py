"""Bind the matched archival campaigns, capture comparisons and replay."""

import argparse
import csv
from fractions import Fraction as Q
from io import TextIOWrapper
from itertools import groupby
from pathlib import Path
import sys
from zipfile import ZipFile

from compare import compare

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-rest-delay-v1")
sys.path.insert(0, str(PARENT))
import run_rest as parent
from run_rest import ARCHIVE, claim, digest, encode, need, read
from rest import DIRECTIONS, HEADER, milliseconds

RECEIPT = OWNER / "docs/results/2026/11-27/yuan-gitt-rest-delay-verification.json"
METHOD = ("README.md", "protocol.json", "compare.py", "run_transfer.py", "audit_transfer.py", "tests/test_compare.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    pin = plan["parent_receipt_sha256"]
    need(digest(RECEIPT) == pin, "pinned first GITT rest receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / name) == sha for name, sha in receipt["files_sha256"].items()),
         "unchanged publisher archive and study")
    _, long, parent_freeze = parent.bind()
    marker = parent.admit(parent_freeze, receipt["freeze_sha256"])
    parent_path = str((PARENT / "results/study.json").relative_to(OWNER))
    earlier = parent.recorded(marker, receipt["files_sha256"][parent_path])
    with ZipFile(ARCHIVE) as z:
        entries = [i for i in z.infolist() if i.filename.startswith("additional_cells_30minrest/")
                   and i.filename.endswith(".csv")]
    short = {Path(i.filename).name.split("_")[0]: i.filename for i in entries}
    need(len(entries) == len(short) and sorted(short) == sorted(long) == plan["cell_labels"]
         and all(i.file_size <= 25000000 for i in entries), "complete short-rest cohort")
    for k in short:
        need(Path(short[k]).stem.split("_")[-1] == Path(long[k]).stem.split("_")[-1], "same cell-type filename suffix")
    freeze = {"study": plan["study"], "parent_receipt_sha256": pin, "archive_sha256": earlier["source_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, short, long, earlier, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned campaign method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(OUT / "first-attempt.json") == marker, "original campaign capture")
    path = OUT / "study.json"
    need(digest(path) == pin, "externally pinned campaign outcome")
    return read(path)


def intake(z, member, plan, long_rest):
    delay = plan["shared_delay_s"]
    end = plan["reference_s"] if long_rest else delay
    curves = {d: [] for d in plan["directions"]}
    totals = dict.fromkeys(curves, Q(0))
    rows = 0
    pulse = None
    with TextIOWrapper(z.open(member), encoding="utf-8-sig", newline="") as file:
        csv_rows = csv.reader(file, strict=True)
        need(tuple(next(csv_rows)) == HEADER, "published capacity and rest columns")
        for step, (key, group) in enumerate(groupby(csv_rows, lambda r: tuple(r[1:5])), start=1):
            state, _, _, logged_step = key
            values = list(group)
            need(int(logged_step) == step and all(len(r) == len(HEADER) and int(r[0]) == rows + i
                                                 for i, r in enumerate(values, 1)), "complete source rows")
            rows += len(values)
            first, last = values[0], values[-1]
            if step <= 2:
                need(state == ("CCCV DChg", "Rest")[step - 1], "known initialization steps")
            elif state in DIRECTIONS:
                direction = DIRECTIONS[state]
                dq = 1000 * Q(last[7])
                need(pulse is None and Q(first[7]) == 0 and dq > 0, "step-local positive capacity increment")
                totals[direction] += dq
                pulse = (direction, {"pulse_step": step, "capacity_row": int(last[0]), "pulse_charge_mAh": dq,
                                     "q_mAh": totals[direction], "pulse_duration_ms": milliseconds(last[9])})
            else:
                need(state == "Rest" and pulse is not None and len(values) == end + 1, "complete immediate rest")
                direction, knot = pulse
                knot["voltage_rows"] = {}
                for second, field in ((delay, "v30_mV"), (end, "v180_mV" if long_rest else "v30_mV")):
                    row = values[second]
                    need(milliseconds(row[9]) == 1000 * second and Q(row[5]) == 0, "literal zero-current landmark")
                    knot[field] = Q(row[6]) * 1000
                    knot["voltage_rows"][str(second)] = int(row[0])
                curves[direction].append(knot)
                pulse = None
    need(pulse is None and all(len(knots) == plan["pulses_per_direction"] for knots in curves.values()), "exact pulse roster")
    return {"rows": rows, "member": member, "curves": curves}


def evaluate(plan, short_names, long_names, earlier, pin):
    pairs = {}
    with ZipFile(ARCHIVE) as z:
        for label in plan["cell_labels"]:
            short = intake(z, short_names[label], plan, False)
            long = intake(z, long_names[label], plan, True)
            before = earlier["cells"][label]
            old = {r["pulse_step"]: r for r in before["rests"]}
            knots = [r for v in long["curves"].values() for r in v]
            need(long["rows"] == before["rows"] and all(
                knot["v180_mV"] == 1000 * Q(old[knot["pulse_step"]]["reference_V"])
                and knot["v30_mV"] - knot["v180_mV"] == Q(old[knot["pulse_step"]]["landmarks"]["1800"]["signed_delta_mV"])
                for knot in knots), "same long-run voltage knots as the first study")
            pairs[label] = {"short": short, "long": long, "comparisons": {
                d: compare(short["curves"][d], long["curves"][d], plan["comparison_band_mV"])
                for d in plan["directions"]}}
    return {"study": plan["study"], "freeze_sha256": pin, "archive_sha256": earlier["source_sha256"], "pairs": pairs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    *bound, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh campaign comparison")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = evaluate(*bound, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical campaign replay")
    print(digest(path))


if __name__ == "__main__":
    main()
