"""Exact static surface-alarm count profiles on the inherited figure."""

import argparse
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from figure import color_columns, overlap_envelopes
from run_core import bitmap, digest, encode, read, require, save, verify

METHOD_FILES = ("README.md", "protocol.json", "alarm.py", "audit_alarm.py", "test_alarm.py")
COUNT_FIELDS = ("hot_guaranteed", "hot_possible", "cool_guaranteed", "cool_possible")


@dataclass(frozen=True)
class Column:
    cell: str
    x: int
    core: tuple[Fraction, Fraction]
    surface: tuple[Fraction, Fraction]

    def witness(self):
        return {"cell": self.cell, "x": self.x, "core_C": self.core, "surface_C": self.surface}


def profiles(hot, cool):
    events = defaultdict(lambda: [0, 0, 0, 0])
    for guaranteed_role, group in enumerate((hot, cool)):
        for column in group:
            for bound, value in enumerate(column.surface):
                events[value][2 * guaranteed_role + bound] += 1
    counts = [len(hot), len(hot), len(cool), len(cool)]
    steps = []
    for limit, drops in sorted(events.items()):
        steps.append((limit, tuple(counts)))
        counts = [count - drop for count, drop in zip(counts, drops, strict=True)]
    steps.append((None, tuple(counts)))
    return steps


def summarize(columns, reference):
    hot = [row for row in columns if row.core[0] > reference]
    cool = [row for row in columns if row.core[1] < reference]
    steps = profiles(hot, cool)

    def readout(threshold):
        return next(counts for end, counts in steps if end is None or threshold <= end)

    report = {
        "legible_columns": len(columns),
        "hot_columns": len(hot),
        "cool_columns": len(cool),
        "unresolved_columns": len(columns) - len(hot) - len(cool),
        "right_closed_steps": steps,
        "equal_threshold_counts": readout(reference),
        "minimum_definitely_wrong_columns": min(len(hot) - counts[1] + counts[2] for _, counts in steps),
        "complete_hot_detection": None,
        "cool_silence_requires_above_C": None,
        "guaranteed_separation_threshold_C_open_closed": None,
        "hot_cool_inversion": None,
    }
    if hot:
        limit = min(row.surface[0] for row in hot)
        report["complete_hot_detection"] = {"highest_threshold_C": limit, "counts": readout(limit)}
    if cool:
        silence = max(row.surface[1] for row in cool)
        report["cool_silence_requires_above_C"] = silence
    if hot and cool:
        if silence < limit:
            report["guaranteed_separation_threshold_C_open_closed"] = (silence, limit)
        hot_witness = min(hot, key=lambda row: row.surface[1])
        cool_witness = max(cool, key=lambda row: row.surface[0])
        gap = cool_witness.surface[0] - hot_witness.surface[1]
        report["hot_cool_inversion"] = {
            "minimum_cool_minus_hot_surface_K": gap,
            "rules_out_separation_even_with_favorable_readings": gap >= 0,
            "hot": hot_witness.witness(),
            "cool": cool_witness.witness(),
        }
    return report


def calculate(base, plan, parent, pin):
    width, raster = bitmap()
    envelopes = {
        panel["cell"]: overlap_envelopes(color_columns(raster, width, panel, base), panel, base)
        for panel in base["panels"]
    }
    results = {}
    for err in base["reading_error_K"]:
        error = Fraction(err)
        columns = {}
        for cell, points in envelopes.items():
            columns[cell] = [
                Column(cell, x,
                       (bounds["core"][0] - error, bounds["core"][1] + error),
                       (bounds["surface"][0] - error, bounds["surface"][1] + error))
                for x, bounds in points.items()
            ]
        columns["pooled"] = [row for rows in columns.values() for row in rows]
        require(len(columns["pooled"]) == parent["totals"][err]["jointly_legible_columns"],
                "all original jointly legible columns retained")
        results[err] = {
            t: {cell: summarize(columns[cell], Fraction(t)) for cell in plan["cohorts"]}
            for t in plan["core_reference_C"]
        }
        pooled = results[err]["30"]["pooled"]
        require(pooled["hot_columns"] - pooled["equal_threshold_counts"][1] ==
                parent["totals"][err]["witness_columns"], "original missed 30 C columns")
    return {"study": plan["study"], "freeze_sha256": pin, "count_fields": COUNT_FIELDS,
            "added_error_K_then_core_reference_C": results}


def bind():
    plan = read(HERE / "protocol.json")
    base = read(HERE.parent / "protocol.json")
    verify(base, plan["parent_freeze_sha256"])
    receipt = HERE.parents[2] / "docs/results/2026/11-27/warwick-core-surface-verification.json"
    require(digest(receipt) == plan["parent_receipt_sha256"], "parent receipt identity")
    parent = HERE.parent / "results/study.json"
    require(digest(parent) == plan["parent_result_sha256"], "parent result identity")
    record = {"study": plan["study"], "before_first_static_alarm_comparison": True,
              "files_sha256": {f: digest(HERE / f) for f in METHOD_FILES}}
    return base, plan, read(parent), record


def admit_freeze(pin, record):
    path = HERE / "freeze.json"
    require(digest(path) == pin and read(path) == record, "pinned static alarm method")
    return {"exclusive": True, "freeze_sha256": pin}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    base, plan, parent, record = bind()
    if args.action == "seal":
        path = HERE / "freeze.json"
        save(path, record)
        print(digest(path))
        return
    marker = admit_freeze(args.freeze_sha256, record)
    folder = HERE / "results"
    if args.action == "capture":
        folder.mkdir()
        save(folder / "first-attempt.json", marker)
        save(folder / "study.json", calculate(base, plan, parent, args.freeze_sha256))
    else:
        require(read(folder / "first-attempt.json") == marker, "original first attempt")
        actual = encode(calculate(base, plan, parent, args.freeze_sha256))
        require((folder / "study.json").read_bytes() == actual, "byte-identical study replay")
    print(digest(folder / "study.json"))


if __name__ == "__main__":
    main()
