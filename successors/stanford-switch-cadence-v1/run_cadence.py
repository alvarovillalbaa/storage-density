"""Freeze, capture and replay the sampled voltage floor sensitivity."""

import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

from cadence import guard, missing_phase

HERE = Path(__file__).resolve().parent
PARENT = HERE.with_name("stanford-switch-latency-v1.0.1")
OWNER = HERE.parents[1]
RECEIPT = OWNER / "docs/results/2026/11-26/stanford-switch-latency-verification.json"
FILES = ("README.md", "protocol.json", "cadence.py", "run_cadence.py", "audit_cadence.py", "tests/test_cadence.py")
sys.path.insert(0, str(PARENT))
import run_v2 as latency
from run_v2 import digest, encode, read, require
sys.path.pop(0)


def bind(plan):
    require(digest(RECEIPT) == plan["latency_receipt_sha256"], "bound latency receipt")
    receipt = read(RECEIPT)
    require(receipt["status"] == "PASS", "accepted latency comparison")
    for path, pin in receipt["files_sha256"].items():
        require(digest(OWNER / path) == pin, f"unchanged latency evidence {path}")
    inherited = read(PARENT / "protocol.json")
    freeze = PARENT / "freeze.json"
    latency.frozen(inherited, digest(freeze))
    plan0 = latency.bind(inherited)
    baseline = read(PARENT / "results/study.json")
    require(baseline["freeze_sha256"] == digest(freeze), "attached continuous comparison")
    return plan0, baseline


def summary(cases, continuous, eligible):
    missing = [name for name in eligible if cases[name]["minimum_mV"] is None]
    missed_control = [name for name in eligible if cases[name]["fails_continuous_common"]]
    row = {"common_minimum_mV": None, "common_last_period_mV": None,
           "continuous_common_mV": continuous, "no_read_phases": missing,
           "fails_continuous_common": missed_control}
    if not missing:
        minimum = max(case["minimum_mV"] for case in cases.values())
        row.update(common_minimum_mV=minimum,
                   common_last_period_mV=max(case["last_period_mV"] for case in cases.values()),
                   binding_traces=[name for name in eligible if cases[name]["minimum_mV"] == minimum])
    return row


def study(plan, plan0, baseline, pin):
    traces = latency.base.load_traces(plan0)
    floor, bias = Q(plan0["floor_V"]), Q(plan0["readout_bias_halfwidth_V"])
    scale = plan0["threshold_codes_per_V"]
    opens = {name: latency.opening(trace, floor) for name, trace in traces.items()}
    require(encode(opens) == encode(baseline["raw_openings"]), "same complete opening roster and work")
    eligible = baseline["eligible"]
    table = {}
    for delay_tag in plan["delay_s"]:
        delay = Q(delay_tag)
        previous = baseline["by_delay_s"][delay_tag]
        continuous = previous["common_on_in_domain_subset"]["threshold_mV"]
        require(continuous is not None, "continuous comparator has a common threshold at every registered delay")
        for name in eligible:
            touch = opens[name]["first_touch_s"]
            require(traces[name].guard(touch, delay, bias, scale) ==
                    previous["cases"][name]["minimum_threshold_mV"], "exact continuous comparator parity")
        table[delay_tag] = {}
        for period_tag in plan["period_s"]:
            period = Q(period_tag)
            cases = {}
            for name in eligible:
                trace = traces[name]
                touch = opens[name]["first_touch_s"]
                case = guard(trace, touch, delay, period, bias, scale)
                miss = missing_phase(trace, touch - delay, period, continuous, bias, scale)
                cases[name] = case | {"fails_continuous_common": miss is not None}
            row = summary(cases, continuous, eligible)
            if (common := row["common_minimum_mV"]) is not None:
                lost = Q(0)
                for name in eligible:
                    trace = traces[name]
                    earliest = trace.first(Q(common, scale) + bias) + delay
                    loss = opens[name]["ideal_work_Wh"] - trace.work(earliest)
                    lost += loss
                    cases[name]["worst_phase_loss_uWh"] = round(loss * 1_000_000)
                row["mean_worst_phase_loss_uWh"] = round(lost * 1_000_000 / len(eligible))
                row["continuous_mean_early_loss_uWh"] = previous["common_on_in_domain_subset"]["mean_foregone_uWh"]
            table[delay_tag][period_tag] = row | {"cases": cases}
    return {"study": plan["version"], "freeze_sha256": pin, "eligible": eligible,
            "opening_failures": baseline["opening_failures"], "right_censored": baseline["right_censored"],
            "raw_openings": opens, "by_delay_then_period": table}


def manifest(plan):
    return {"study": plan["version"], "before_first_sampled_comparator_fit": True,
            "files_sha256": {name: digest(HERE / name) for name in FILES}}


def frozen(plan, pin):
    path = HERE / "freeze.json"
    require(pin == digest(path) and read(path) == manifest(plan), "external pin and unchanged cadence method")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    plan0, baseline = bind(plan)

    def save(path, record):
        body = encode(record)
        if args.action == "replay":
            require(path.read_bytes() == body, f"byte-identical replay {path.name}")
        else:
            with path.open("xb") as file:
                file.write(body)

    if args.action == "freeze":
        path = HERE / "freeze.json"
        save(path, manifest(plan))
        print(digest(path))
        return
    pin = args.freeze_sha256
    frozen(plan, pin)
    target = HERE / "results"
    if args.action == "capture":
        target.mkdir()
    save(target / "first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    save(target / "study.json", study(plan, plan0, baseline, pin))
    print(json.dumps({"status": "PASS", "study_sha256": digest(target / "study.json")}))


if __name__ == "__main__":
    main()
