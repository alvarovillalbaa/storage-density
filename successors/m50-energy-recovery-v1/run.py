"""Capture or replay cell-terminal energy recovery on the unchanged Maccor logs."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
from hashlib import md5, sha256
import io
import json
from pathlib import Path
import runpy
from statistics import mean
from typing import NamedTuple

from meter import integrate, recovery, require


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.parent / "m50-lab-transfer-v1"
PV = ROOT / "energy-orchestration/successors/pv-matched-service-v1"
FROZEN = ("README.md", "protocol.json", "meter.py", "run.py", "tests/test_meter.py")


class Sample(NamedTuple):
    test_s: Q
    step_s: Q
    current: Q
    volts: Q
    ah: Q
    wh: Q
    cell_c: Q
    chamber_c: Q
    mode: str
    cycle: int
    stop: str


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, default=str) + "\n").encode()


def parents(plan):
    for stem, folder in (("parent", PARENT), ("pv", PV)):
        require(digest(folder / "freeze.json") == plan[f"{stem}_freeze_sha256"]
                and digest(folder / "results/study.json") == plan[f"{stem}_result_sha256"], "accepted parent studies")
    bound = load(PARENT / "freeze.json")["files_sha256"]
    for path in ("source-manifest.json", "protocol.json", "chen.py"):
        require(digest(PARENT / path) == bound[path], f"bound original source {path}")
    pv_protocol = PV / "protocol.json"
    require(digest(pv_protocol) == load(PV / "freeze.json")["files_sha256"]["protocol.json"],
            "authored AC round-trip comparator")
    pv_round_trip = Q(load(pv_protocol)["one_way_efficiency"]) ** 2
    require(pv_round_trip == Q(81, 100), "registered numeric comparator")
    return pv_round_trip


def records(spec, header):
    path = PARENT / "source" / spec["filename"]
    raw = path.read_bytes()
    require(len(raw) == spec["bytes"] and md5(raw).hexdigest() == spec["publisher_md5"]
            and sha256(raw).hexdigest() == spec["sha256"], "published Maccor source bytes")
    fields = ("Test Time [s]", "Step Time [s]", "Current [A]", "Voltage [V]", "Capacity [Ah]",
              "Energy [Wh]", "Temperature Cell [degC]", "Temperature Chamber [degC]")
    phases = defaultdict(list)
    with io.StringIO(raw.decode("utf-8"), newline="") as stream:
        front = csv.reader(stream, strict=True)
        preamble = [next(front)[:2] for _ in range(13)]
        require(preamble[2] == ["Tester", "Maccor #3"] and preamble[7] == ["C Rate", "5"], "frozen cycler preamble")
        reader = csv.DictReader(stream, strict=True)
        require(reader.fieldnames == header, "original units and fields")
        previous = Q(0)
        for number, row in enumerate(reader, 1):
            sample = Sample(*(Q(row[k]) for k in fields), row["Md"], int(row["Cycle C"]), row["ES"])
            require(int(row["Rec"]) == number and row["Cycle P"] == "0" and sample.test_s >= previous,
                    "whole chronological records")
            require(sample.current >= 0 and sample.volts > 0, "recorded magnitudes")
            phases[int(row["Step"])].append(sample)
            previous = sample.test_s
    require(list(phases) == list(range(1, 25)), "complete published course of steps")
    return phases


def checked_stage(rows, modes, end_status, limits):
    require(len(rows) > 1 and all(row.mode in modes for row in rows) and rows[-1].stop == end_status,
            "observed mode and expected logged termination")
    clock_offsets = [row.test_s - row.step_s for row in rows]
    require(max(clock_offsets) - min(clock_offsets) <= Q(limits["maximum_instage_clock_offset_spread_s"]),
            "matching clocks within each step")
    return rows


def rest(rows, limits):
    stage = checked_stage(rows, ("R", "SBr"), "129", limits)
    require(stage[-1].step_s == Q(limits["rest_duration_s"]) and all(r.current == 0 for r in stage),
            "logged zero-current two-hour rest")
    return {k: getattr(stage[-1], k) for k in ("volts", "cell_c", "chamber_c")}


def active(rows, limits):
    total = integrate(rows, "test_s", Q(limits["maximum_active_interval_s"]))
    ah = rows[-1].ah - rows[0].ah
    wh = rows[-1].wh - rows[0].wh
    require(min(total["Ah"], total["Wh"], ah, wh) > 0 and all(r.current > 0 for r in rows),
            "positive terminal and counter transfers")
    return {**total, "cycler_counter_Wh": wh, "cycler_counter_Ah": ah,
            "integral_minus_counter_Wh": total["Wh"] - wh, "integral_minus_counter_Ah": total["Ah"] - ah}


def score_cycle(cell, group, plan, phases, archived):
    step = group["discharge_step"]
    limits = plan["metrology"]
    high = rest(phases[step - 1], limits)
    low = rest(phases[step + 1], limits)
    samples = checked_stage(phases[step], ("D",), "133", limits)
    require(all(r.cycle == archived["expected_cycle"] for r in samples), "same accepted discharge cycle")
    discharge = active(samples, limits)
    earlier = integrate(samples, "step_s", Q(limits["maximum_active_interval_s"]))
    require(abs(float(earlier["Wh"]) - archived["full_logged_step_energy_wh"]) <= 1e-10
            and abs(float(discharge["cycler_counter_Wh"]) - archived["logged_counter_change_wh"]) <= 1e-10,
            "parent compares identical discharge data on the step clock")
    output = {"cell": cell, "current_A": Q(group["current_A"]), "discharge_step": step,
              "discharge": discharge, "rest_before_discharge": high, "rest_after_discharge": low}
    if not group["following_charge_steps"]:
        require(group["final_rest_step"] is None and step + 2 == max(phases)
                and phases[step + 2][-1].mode == "O", "archive ends before recharge")
        return {**output, "status": "return_unobserved"}
    cc_step, cv_step = group["following_charge_steps"]
    cc = checked_stage(phases[cc_step], ("C",), "133", limits)
    cv = checked_stage(phases[cv_step], ("C",), "132", limits)
    gap = cv[0].test_s - cc[-1].test_s
    require(step + 2 == cc_step and cv_step == cc_step + 1 and cv_step + 1 == group["final_rest_step"]
            and 0 < gap <= Q(limits["maximum_cc_cv_join_s"])
            and cc[-1].wh <= cv[0].wh and cc[-1].ah <= cv[0].ah, "continuous measured CC to CV join")
    charge = active(cc + cv, limits)
    returned = rest(phases[group["final_rest_step"]], limits)
    return {**output, "charge": charge, "status": "return_observed", "rest_after_recharge": returned,
            "top_rest_delta": {k: returned[k] - high[k] for k in high}, "cc_to_cv_gap_s": gap,
            "recovery": recovery(discharge, charge),
            "cycler_counter_ratio": discharge["cycler_counter_Wh"] / charge["cycler_counter_Wh"]}


def predict_heldout(rows):
    samples = []
    for row in rows:
        training = [x for x in rows if x["cell"] != row["cell"]]
        y = row["recovery"]["ratio"]
        constant = mean(x["recovery"]["ratio"] for x in training)
        matched = mean(x["recovery"]["ratio"] for x in training if x["current_A"] == row["current_A"])
        samples.append({"cell": row["cell"], "current_A": row["current_A"],
                        "constant_abs_error": abs(constant - y), "matched_abs_error": abs(matched - y)})
    return {"samples": samples, "constant_MAE": mean(x["constant_abs_error"] for x in samples),
            "current_matched_MAE": mean(x["matched_abs_error"] for x in samples)}


def calculate(plan, pin):
    pv = parents(plan)
    source = load(PARENT / "source-manifest.json")
    parent = load(PARENT / "protocol.json")
    accepted = {(row["cell"], row["step"]): row for row in load(PARENT / "results/study.json")["chen"]}
    header = runpy.run_path(str(PARENT / "chen.py"))["HEADER"]
    require(source["doi"] == parent["chen_doi"] == plan["dataset_doi"] and source["license"] == "CC BY 4.0",
            "source identity and reuse rights")
    output = []
    for entry in source["files"]:
        cell = Path(entry["filename"]).stem.removeprefix("LGM50_cell")
        phases = records(entry, header)
        for group in plan["pairs"]:
            step = group["discharge_step"]
            earlier = accepted[cell, step] | {"expected_cycle": parent["chen_discharge_steps"][str(step)]["cycle_c"]}
            output.append(score_cycle(cell, group, plan, phases, earlier))
    closed = [r for r in output if r["status"] == "return_observed"]
    require(len(output) == 12 and len(closed) == 9, "three complete rates and three missing returns")
    monotone = {}
    for cell in parent["chen_cells"]:
        ordered = sorted((r for r in closed if r["cell"] == cell), key=lambda r: r["current_A"])
        monotone[cell] = {key: all(a > b for a, b in zip(v, v[1:])) for key, v in (
            ("integrated", [r["recovery"]["ratio"] for r in ordered]),
            ("cycler_counter", [r["cycler_counter_ratio"] for r in ordered]),
        )}
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin, "dataset_doi": plan["dataset_doi"],
            "numeric_ac_bus_reference_ratio": pv, "cycles": output, "decreasing_by_rate": monotone,
            "whole_cell_holdout": predict_heldout(closed),
            "counts": {"discharges": len(output), "with_recharge": len(closed),
                       "discharge_intervals": sum(r["discharge"]["intervals"] for r in output),
                       "recharge_intervals": sum(r["charge"]["intervals"] for r in closed)}}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("freeze", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    args = cli.parse_args()
    plan = load(HERE / "protocol.json")
    freeze = HERE / "freeze.json"
    manifest = {"version": plan["version"], "before_first_recovery_comparison": True,
                "files_sha256": {name: digest(HERE / name) for name in FROZEN}}
    if args.action == "freeze":
        parents(plan)
        with freeze.open("xb") as stream:
            stream.write(encoded(manifest))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == manifest, "external pin and frozen recovery method")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()
        with (out / "first-attempt.json").open("xb") as stream:
            stream.write(encoded({"freeze_sha256": pin, "exclusive": True}))
    body = encoded(calculate(plan, pin))
    result = out / "study.json"
    if args.action == "capture":
        with result.open("xb") as stream:
            stream.write(body)
    else:
        require(body == result.read_bytes(), "byte-identical recovery replay")
    print(json.dumps({"status": "PASS", "freeze_sha256": pin, "study_sha256": digest(result)}))


if __name__ == "__main__":
    main()
