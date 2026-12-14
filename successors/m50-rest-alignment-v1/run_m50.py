"""Freeze and replay the independent Warwick finite-rest compatibility study."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
GITT = HERE.with_name("gitt-rest-voltage-threshold-v1")
sys.path.insert(0, str(GITT))
import run_threshold as nmc
from run_threshold import OWNER, claim, digest, encode, need, read
from transfer import threshold

LAB = HERE.with_name("m50-lab-transfer-v1")
RECOVERY = HERE.with_name("m50-energy-recovery-v1")
GITT_RECEIPT = OWNER / "docs/results/2026/11-27/gitt-rest-voltage-threshold-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "transfer.py", "run_m50.py", "audit_m50.py", "tests/test_transfer.py")


def bind():
    plan = read(HERE / "protocol.json")
    need(digest(GITT_RECEIPT) == plan["gitt_receipt_sha256"], "pinned NMC comparator")
    receipt = read(GITT_RECEIPT)
    need(receipt["status"] == "PASS" and all(digest(OWNER / p) == h for p, h in receipt["files_sha256"].items()),
         "accepted exact NMC comparator")
    _, previous, _, _, _, _, freeze = nmc.bind()
    marker = nmc.admit(freeze, receipt["freeze_sha256"])
    study_path = str((GITT / "results/study.json").relative_to(OWNER))
    earlier = nmc.recorded(marker, receipt["files_sha256"][study_path])
    result = earlier["cohorts"]["all_landmarks"]["models"]["finite_droop"]
    tolerance, upper = map(Q, result["halfwidth_mV"])
    span = Q(result["upper_fit"]["offset_span_mAh"][1])
    need(tolerance == upper and previous["delays_seconds"] == plan["delays_s"]
         and previous["model_roles"] == plan["model_roles"], "same previous assumptions")
    source_metadata = {}
    for directory, key in ((LAB, "source_freeze_sha256"), (RECOVERY, "recovery_freeze_sha256")):
        path = directory / "freeze.json"
        need(digest(path) == plan[key], f"pinned {directory.name} source binding")
        pins = read(path)["files_sha256"]
        for name, pin in pins.items():
            need(digest(directory / name) == pin, f"pinned archived file {name}")
        source_metadata[key] = plan[key]
    source = read(LAB / "source-manifest.json")
    need(source["doi"] == plan["source_doi"] and source["license"] == "CC BY 4.0", "same Warwick electrical source")
    freeze = {"study": plan["study"], "before_first_warwick_alignment": True,
              "source_freezes": source_metadata, "gitt_receipt_sha256": plan["gitt_receipt_sha256"],
              "files_sha256": {name: digest(HERE / name) for name in METHOD}}
    return plan, source, Q(previous["finite_maximum_droop_mV_per_mAh"]), span, tolerance, freeze


def admit(freeze, pin):
    need(digest(FREEZE) == pin and read(FREEZE) == freeze, "externally pinned M50 alignment method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    need(read(OUT / "first-attempt.json") == marker, "original M50 alignment attempt")
    p = OUT / "study.json"
    need(digest(p) == pin, "externally pinned M50 alignment result")
    return read(p)


def landmarks(active, rest, delays, lag):
    selected = {}
    for delay in delays:
        i = next(j for j, row in enumerate(rest) if row.step_s - rest[0].step_s >= delay)
        elapsed = rest[i].step_s - rest[0].step_s
        need(elapsed - delay <= lag, "near the registered rest target")
        selected[len(active) + i] = (delay, elapsed)
    need(len(selected) == len(delays), "distinct paired landmark rows")
    lower = upper = Q(0)
    output = []
    for j, (a, b) in enumerate(pairwise(active + rest[:max(selected) + 1 - len(active)]), 1):
        dt_hours_to_milli = (b.test_s - a.test_s) * Q(5, 18)
        need(dt_hours_to_milli >= 0, "ordered test clock")
        lower += dt_hours_to_milli * min(a.current, b.current)
        upper += dt_hours_to_milli * max(a.current, b.current)
        if j in selected:
            delay, elapsed = selected[j]
            output.append({"delay_s": delay, "elapsed_s": elapsed, "test_s": b.test_s,
                           "voltage_mV": 1000 * b.volts, "integrated_mAh": [lower, upper]})
    return output


def intake(plan, source):
    sys.path.insert(0, str(RECOVERY))
    recovery = runpy.run_path(str(RECOVERY / "run.py"))
    header = runpy.run_path(str(LAB / "chen.py"))["HEADER"]
    limits = read(RECOVERY / "protocol.json")["metrology"]
    rows = []
    for spec in source["files"]:
        cell = Path(spec["filename"]).stem.removeprefix("LGM50_cell")
        phases = recovery["records"](spec, header)
        for step in plan["discharge_steps"]:
            active = recovery["checked_stage"](phases[step], ("D",), "133", limits)
            rest = phases[step + 1]
            recovery["rest"](rest, limits)
            need(all(p.current > 0 for p in active), "positive discharge magnitude")
            label = f"{cell}/{step}"
            rows.extend(r | {"label_min": label, "cell": cell, "discharge_step": step}
                        for r in landmarks(active, rest, plan["delays_s"], Q(plan["maximum_landmark_lag_s"])))
    need([(r["cell"], r["discharge_step"], r["delay_s"]) for r in rows]
         == [(c, s, d) for c in plan["cells"] for s in plan["discharge_steps"] for d in plan["delays_s"]],
         "all registered discharges and delays")
    return rows


def calculate(plan, source, rate, span, reference, pin):
    readings = intake(plan, source)
    cohorts = {cell: [r for r in readings if r["cell"] == cell] for cell in plan["cells"]}
    cohorts["pooled"] = readings
    caps = {"common_origin": Q(0), "gitt_finite_span": span}
    models = {"order_relaxation": None, "finite_droop": rate}
    need(list(caps) == plan["origin_span_roles"] and list(models) == plan["model_roles"], "registered model arms")
    cases = {}
    for cohort, rows in cohorts.items():
        labels = list(dict.fromkeys(r["label_min"] for r in rows))
        cases[cohort] = {name: {model: threshold(labels, rows, droop, cap, plan, reference)
                               for model, droop in models.items()} for name, cap in caps.items()}
    return {"study": plan["study"], "freeze_sha256": pin, "samples": readings,
            "gitt_tolerance_mV": reference, "gitt_finite_span_mAh": span, "maximum_droop_mV_per_mAh": rate,
            "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    args = parser.parse_args()
    *data, freeze = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh Warwick alignment version")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = calculate(*data, args.freeze_sha256)
    path = OUT / "study.json"
    if args.action == "capture":
        claim(path, result)
    else:
        need(path.read_bytes() == encode(result), "byte-identical M50 alignment replay")
    print(digest(path))


if __name__ == "__main__":
    main()
