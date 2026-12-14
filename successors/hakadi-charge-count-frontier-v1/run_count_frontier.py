"""Recheck the first candidate counts against matched half-window recharge."""

import argparse
from fractions import Fraction as Q
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("hakadi-charge-half-window-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-half-window-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_half_window as parent
from run_half_window import (MICRO, LiteralMeans, MeanMarks, Trace, allowed_starts, analyze, claim, digest,
                             emit, literal_starts, need, phase, read, source_phase)


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["half_window_receipt_sha256"]
    need(digest(RECEIPT) == pin and receipt["exact_replay"] and receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified half-window producer")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.is_relative_to(ROOT) and src.resolve() == src and digest(src) == expected, "confined verified input")
    _, inputs, sizing, matched, original = parent.bind()
    before = parent.OUT / "study.json"
    need(read(parent.FREEZE) == original and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(before) == receipt["study_sha256"] and read(parent.OUT / "first-attempt.json") == {
             "study": original["study"], "freeze_sha256": receipt["freeze_sha256"]}, "same half-window capture")
    method = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in ("README.md", "protocol.json", "run_count_frontier.py")}}
    return plan, inputs, sizing, matched, read(before), method


def build(plan, inputs, sizing, matched, halves, marker, literal=False):
    _, rq, entries, _, source = inputs
    traces = []
    sample_count = 0
    for i, entry in enumerate(entries):
        if literal:
            rows = source_phase(entry, rq["selection"])
            points = [(t, v, amp) for _, t, v, amp in rows]
            old = next(x for x in source["recharges"] if x["file"] == entry["name"])
            need([rows[0][0], rows[-1][0]] == old["csv_rows_inclusive"]
                 and len(points) == old["samples"], "same literal recharge samples")
        else:
            points, _, _ = phase(entry, rq)
        model = (LiteralMeans if literal else MeanMarks)(points, rq["window_ms"], rq["maximum_observed_gap_ms"])
        traces.append(Trace(i, entry["cell"], points, model))
        sample_count += len(points)
    target = 80 * Q(sizing["voltage_brackets"]["80"]["required_terminal_W_per_string"])
    need(target == 80 * Q(halves["required_terminal_W_per_string"]) and rq["window_ms"] == 10_000,
         "same packed terminal power and averaging duration")
    settings = plan | {"refinement_voltage_ticks": -1}
    results = []
    for cap, n in plan["cases"]:
        key = str(cap)
        current_only = matched["curves"][key]["status"][str(n-1)]
        if current_only == "excluded":
            method = "full_window_upper"
            obstruction = Q(matched["curves"][key]["matched_power_enclosure_W"][1])
            need(obstruction * (n-1) < target, "previous complete-window exclusion")
        else:
            method = "half_window_difference"
            need(n-1 == 80 and halves["cases"][key]["minimum_half_current_difference_A"][0] is not None,
                 "same previous half-window exclusion")
            obstruction = Q(halves["cases"][key]["minimum_half_current_difference_A"][0])
            need(obstruction > 0, "positive exact half-window discrepancy")
        card = analyze(settings, traces, cap, ceil(MICRO * target/n), literal_starts if literal else allowed_starts, literal)
        exact = card["minimum_half_current_difference_A"] == [0, 0]
        witness = card["witness"]
        attaining = sum(Q(x["lower_power_W"]) for x in witness["windows"]) if exact and witness else None
        need(not exact or (attaining is not None and attaining * n >= target), "attaining archived match clears power floor")
        results.append({"cap_ticks": cap, "count": n, "smaller_count": n-1, "smaller_count_exclusion": method,
                        "smaller_count_obstruction": obstruction, "required_terminal_W": target/n,
                        "exact_half_match": exact, "witness_terminal_lower_W": attaining, "windows": card})
    return marker | {"charge_window_ms": rq["window_ms"], "voltage_tick_V": sizing["voltage_tick_V"],
                     "pack_terminal_requirement_W": target, "source_samples": sample_count, "cases": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh candidate count study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned count frontier method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned count frontier result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same exact count frontier")
    if args.action == "replay":
        print(args.study_sha256)
    else:
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "cases_checked": len(result["cases"]), "samples_checked": result["source_samples"],
                                      "exact_matches_checked": sum(r["exact_half_match"] for r in result["cases"])}))


if __name__ == "__main__":
    main()
