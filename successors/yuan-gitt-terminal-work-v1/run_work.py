"""Bind the original runs and capture equal-charge terminal-work comparisons."""

import argparse
import csv
from fractions import Fraction as Q
from io import TextIOWrapper
from itertools import groupby
from pathlib import Path
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("yuan-gitt-campaign-transfer-v1")
sys.path.insert(0, str(PARENT))
import run_transfer as parent
from run_transfer import ARCHIVE, DIRECTIONS, HEADER, claim, digest, encode, need, read

RECEIPT = OWNER / "docs/results/2026/11-27/yuan-gitt-campaign-transfer-verification.json"
METHOD = ("README.md", "protocol.json", "work.py", "run_work.py", "audit_work.py", "tests/test_work.py")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned campaign receipt")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
         "unchanged campaign evidence")
    _, short, long, _, frozen = parent.bind()
    born = parent.admit(frozen, receipt["freeze_sha256"])
    file = PARENT / "results/study.json"
    pin = receipt["files_sha256"][str(file.relative_to(OWNER))]
    observed = parent.recorded(born, pin)
    need(observed["archive_sha256"] == receipt["source"]["archive_sha256"]
         and all(observed["pairs"][k]["short"]["member"] == v for k, v in short.items())
         and all(observed["pairs"][k]["long"]["member"] == v for k, v in long.items()),
         "unchanged archive and ten member identities")
    freeze = {"study": plan["study"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "parent_study_sha256": pin, "archive_sha256": observed["archive_sha256"],
              "files_sha256": {p: digest(HERE / p) for p in METHOD}}
    return plan, observed, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned terminal-work method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    p = OUT / "study.json"
    need(read(OUT / "first-attempt.json") == marker, "original terminal-work capture")
    need(digest(p) == pin, "externally pinned terminal-work result")
    return read(p)


def branch_totals(run):
    return {d: Q(rows[-1]["q_mAh"]) / 1000 for d, rows in run["curves"].items()}


def load_member(z, prior, queries):
    from work import at_charge

    pulses = {"charge": [], "discharge": []}
    work = dict.fromkeys(pulses, Q(0))
    processed = dict.fromkeys(pulses, Q(0))
    cuts = {d: {Q(0): {"prefix_energy_Wh": Q(0), "source_rows": None}} for d in pulses}
    candidates = {r["pulse_step"]: (d, r) for d, rows in prior["curves"].items() for r in rows}
    rows = 0
    with TextIOWrapper(z.open(prior["member"]), encoding="utf-8-sig", newline="") as stream:
        records = csv.reader(stream, strict=True)
        need(tuple(next(records)) == HEADER, "published work columns")
        for step, (raw_step, block) in enumerate(groupby(records, key=lambda r: r[4]), start=1):
            group = list(block)
            need(int(raw_step) == step and all(int(r[0]) == rows + i for i, r in enumerate(group, start=1)),
                 "complete ordered campaign records")
            rows += len(group)
            first, last = group[0], group[-1]
            if step not in candidates:
                need(first[1] in ("Rest", "CCCV DChg"), "only rests and preparation outside matched branches")
                continue
            direction, precedent = candidates[step]
            capacity, energy = Q(last[7]), Q(last[8])
            need(DIRECTIONS[first[1]] == direction and Q(first[7]) == Q(first[8]) == 0
                 and capacity > 0 and energy > 0 and int(last[0]) == precedent["capacity_row"]
                 and capacity * 1000 == Q(precedent["pulse_charge_mAh"])
                 and (not pulses["discharge"] or direction == "discharge"),
                 "same positive pulse clocks and reversal")
            before = processed[direction]
            for q in queries[direction]:
                if before < q <= before + capacity:
                    portion, bracket = at_charge(group, q - before)
                    need(0 < portion <= energy, "interpolated work lies within the pulse")
                    cuts[direction][q] = {"prefix_energy_Wh": work[direction] + portion, "source_rows": bracket}
            processed[direction] += capacity
            work[direction] += energy
            pulses[direction].append({"end_row": int(last[0]), "capacity_Ah": capacity, "energy_Wh": energy})
    need(rows == prior["rows"] and all(len(p) == 20 for p in pulses.values())
         and all(set(qs) <= cuts[d].keys() for d, qs in queries.items()) and processed == branch_totals(prior),
         "reconciled campaign pulse and throughput roster")
    return {"rows": rows, "pulses": pulses, "work": work, "cuts": cuts}


def evaluate(plan, earlier, pin, intake):
    from work import paired_work

    result = {}
    fractions = plan["fractions_of_common_charge"]
    with ZipFile(ARCHIVE) as archive:
        for label, pair in earlier["pairs"].items():
            totals = {k: branch_totals(pair[k]) for k in ("short", "long")}
            shared = min(q for branch in totals.values() for q in branch.values())
            depths = {f: Q(f) * shared for f in fractions}
            campaigns = {}
            for name, ends in totals.items():
                queries = {"charge": {ends["charge"] - q for q in depths.values()}, "discharge": set(depths.values())}
                info = intake(archive, pair[name], queries)
                recorded_work = info["work"]
                windows = {}
                for f, q in depths.items():
                    start = info["cuts"]["charge"][ends["charge"] - q]
                    end = info["cuts"]["discharge"][q]
                    windows[f] = paired_work(q, recorded_work["charge"] - start["prefix_energy_Wh"], end["prefix_energy_Wh"]) | {
                        "charge_start_rows": start["source_rows"], "discharge_stop_rows": end["source_rows"]}
                campaigns[name] = {
                    "member": pair[name]["member"], "rows": info["rows"], "pulses": info["pulses"],
                    "total_charge_mAh": ends["charge"] * 1000, "total_discharge_mAh": ends["discharge"] * 1000,
                    "total_charge_mWh": recorded_work["charge"] * 1000, "total_discharge_mWh": recorded_work["discharge"] * 1000,
                    "whole_branch_capacity_ratio": ends["discharge"] / ends["charge"],
                    "whole_branch_work_ratio": recorded_work["discharge"] / recorded_work["charge"],
                    "equal_charge_windows": windows,
                }
            result[label] = {"type": Path(pair["short"]["member"]).stem.rsplit("_", 1)[-1],
                             "common_mAh": 1000 * shared, "runs": campaigns,
                             "long_minus_short_ratio": {
                                 f: campaigns["long"]["equal_charge_windows"][f]["terminal_work_ratio"] -
                                    campaigns["short"]["equal_charge_windows"][f]["terminal_work_ratio"] for f in fractions}}
    return {"study": plan["study"], "freeze_sha256": pin, "archive_sha256": earlier["archive_sha256"], "pairs": result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    plan, earlier, frozen = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh terminal-work study")
        claim(FREEZE, frozen)
        print(digest(FREEZE))
        return
    marker = admit(frozen, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = evaluate(plan, earlier, args.freeze_sha256, load_member)
    file = OUT / "study.json"
    if args.action == "capture":
        claim(file, result)
    else:
        need(file.read_bytes() == encode(result), "byte-identical terminal-work replay")
    print(digest(file))


if __name__ == "__main__":
    main()
