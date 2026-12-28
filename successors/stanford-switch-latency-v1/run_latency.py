"""Freeze, capture and reproduce the Stanford disconnect timing sensitivity."""

import argparse
import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path

from latency import Trace


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
RAW = HERE.with_name("stanford-discharge-energy-v1") / "step5.csv.gz"
RECEIPT = OWNER / "docs/results/2026/11-26/stanford-bypass-minimum-verification.json"
FILES = ("README.md", "protocol.json", "latency.py", "run_latency.py", "audit_latency.py", "tests/test_latency.py")


def require(test, explanation):
    if not test:
        raise ValueError(explanation)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(record):
    return (json.dumps(record, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def roster(plan):
    co = plan["cohort"]
    return {f"{m}_k{k}_{c}C_{t:02d}degC.xlsx": f"{m}/{t}C/{c}C"
            for m, k, t, c in product(co["models"], co["cells"], co["temperature_C"], co["label_rate_C"])}


def bind(plan):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned prior work receipt")
    prior = read(RECEIPT)
    source = prior["source"]
    require(prior["status"] == "PASS" and source["dataset_doi"] == plan["dataset_doi"] and
            source["cell_traces"] == len(roster(plan)) and source["raw_samples"] == plan["cohort"]["raw_samples"],
            "same accepted cohort")
    for name, pin in prior["files_sha256"].items():
        require(digest(OWNER / name) == pin, f"unchanged prior work {name}")
    require(digest(RAW) == source["raw_projection_sha256"] == plan["projection_sha256"], "pinned raw discharge projection")


def load_traces(plan):
    observed = {}
    rows = 0
    with gzip.open(RAW, "rt", newline="", encoding="ascii") as stream:
        csv_rows = csv.DictReader(stream)
        require(csv_rows.fieldnames == ["workbook", "step_s", "voltage_v", "current_a", "surface_c"], "archive fields")
        for name, records in groupby(csv_rows, key=lambda row: row["workbook"]):
            require(name not in observed, "one contiguous chunk for each workbook")
            data = [(Q(row["step_s"]), Q(row["voltage_v"]), -Q(row["current_a"])) for row in records]
            observed[name] = Trace(data)
            rows += len(data)
    require(observed.keys() == roster(plan).keys() and rows == plan["cohort"]["raw_samples"], "full archived cohort")
    return observed


def discharge(trace, touch, code, delay, bias, scale):
    early, late = trace.endpoints(code, delay, bias, scale)
    require(early is not None and late is not None and 0 <= early <= late <= touch, "entire bias range fits the deadline")
    work = trace.work(early)
    return {"earliest_complete_s": early, "latest_complete_s": late, "earliest_work_Wh": work}


def study(plan, pin, traces):
    scale = plan["threshold_codes_per_V"]
    bias, floor = Q(plan["readout_bias_halfwidth_V"]), Q(plan["floor_V"])
    base = (floor + bias) * scale
    require(base.denominator == 1, "bias-only guard on code lattice")
    baseline = {}
    for name, trace in traces.items():
        touch = trace.first(floor)
        require(touch is not None and trace.voltage[0] >= floor, "all first touches supported after in-domain opening")
        baseline[name] = {"first_touch_s": touch, "ideal_work_Wh": trace.work(touch)}

    by_delay = {}
    groups = roster(plan)
    for delay_label in plan["delay_s"]:
        delay = Q(delay_label)
        codes = {k: trace.guard(baseline[k]["first_touch_s"], delay, bias, scale) for k, trace in traces.items()}
        missed = sorted(n for n, code in codes.items() if code is None)
        shared = max(codes.values()) if not missed else None
        cases = {}
        for name, code in codes.items():
            trace = traces[name]
            touch = baseline[name]["first_touch_s"]
            if code is None:
                cases[name] = {"minimum_threshold_mV": None, "deadline_s": touch - delay}
                continue
            _, previous = trace.endpoints(code - 1, delay, bias, scale)
            require(previous is None or previous > touch, "one less millivolt misses the deadline")
            local = discharge(trace, touch, code, delay, bias, scale)
            shared_run = discharge(trace, touch, shared, delay, bias, scale) if shared is not None else None
            cases[name] = {"minimum_threshold_mV": code, "deadline_s": touch - delay, "local_guard": local, "common_guard": shared_run}
        row = {"common_threshold_mV": shared, "too_late_even_at_opening": missed, "cases": cases}
        if shared is not None:
            row["binding_traces"] = sorted(k for k, code in codes.items() if code == shared)
            row["common_increment_above_bias_mV"] = shared - base.numerator
            work = {n: (baseline[n]["ideal_work_Wh"] - r["common_guard"]["earliest_work_Wh"],
                        r["local_guard"]["earliest_work_Wh"] - r["common_guard"]["earliest_work_Wh"])
                    for n, r in cases.items()}
            row["mean_common_foregone_uWh"], row["mean_incremental_common_uWh"] = (
                round(sum(xs) * 1_000_000 / len(work)) for xs in zip(*work.values(), strict=True))
            row["by_model_condition"] = {}
            for label in sorted(set(groups.values())):
                names = [n for n, g in groups.items() if g == label]
                row["by_model_condition"][label] = {"group_minimum_threshold_mV": max(codes[n] for n in names),
                    "mean_incremental_common_uWh": round(sum(work[n][1] for n in names) * 1_000_000 / len(names))}
        by_delay[delay_label] = row

    inverse = {}
    for margin in plan["fixed_additional_guard_mV"]:
        code = base.numerator + margin
        allowed = {n: baseline[n]["first_touch_s"] - trace.first(Q(code, scale) - bias) for n, trace in traces.items()}
        worst = min(allowed.values())
        inverse[str(margin)] = {"threshold_mV": code, "supported_delay_s": worst,
                                "binding_traces": sorted(n for n, budget in allowed.items() if budget == worst),
                                "by_trace_supported_delay_s": allowed}
    return {"study": plan["version"], "freeze_sha256": pin, "baseline": baseline, "by_delay_s": by_delay,
            "by_additional_guard_mV": inverse}


def manifest(plan):
    return {"study": plan["version"], "before_first_latency_scores": True,
            "files_sha256": {name: digest(HERE / name) for name in FILES}}


def frozen(plan, pin):
    path = HERE / "freeze.json"
    require(pin == digest(path) and read(path) == manifest(plan), "external pin and unchanged latency method")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    bind(plan)

    def save(path, record):
        data = encode(record)
        if args.action == "replay":
            require(path.read_bytes() == data, f"byte-identical replay {path.name}")
        else:
            with path.open("xb") as file:
                file.write(data)

    if args.action == "freeze":
        save(HERE / "freeze.json", manifest(plan))
        print(digest(HERE / "freeze.json"))
        return
    pin = args.freeze_sha256
    frozen(plan, pin)
    target = HERE / "results"
    if args.action == "capture":
        target.mkdir()
    save(target / "first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    save(target / "study.json", study(plan, pin, load_traces(plan)))
    print(json.dumps({"status": "PASS", "study_sha256": digest(target / "study.json")}))


if __name__ == "__main__":
    main()
