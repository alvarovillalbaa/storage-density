"""Capture the latency sensitivity with opening support explicitly classified."""

import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
FIRST = HERE.with_name("stanford-switch-latency-v1")
FILES = ("README.md", "protocol.json", "run_v2.py", "audit_v2.py", "tests/test_v2.py")
sys.path.insert(0, str(FIRST))
import run_latency as base
from run_latency import digest, discharge, encode, read, require
sys.path.pop(0)


def bind(plan):
    inherited = read(FIRST / "protocol.json")
    base.frozen(inherited, plan["parent_freeze_sha256"])
    base.bind(inherited)
    attempt = FIRST / "results/first-attempt.json"
    require(digest(attempt) == plan["parent_attempt_sha256"], "preserved first attempt")
    return inherited


def opening(trace, floor):
    first = trace.voltage[0]
    row = {"opening_voltage_V": first, "state": "already_below_floor"}
    if first >= floor:
        touch = trace.first(floor)
        row["state"] = "right_censored"
        if touch is not None:
            row |= {"state": "in_domain_touch", "first_touch_s": touch, "ideal_work_Wh": trace.work(touch)}
    return row


def common_code(names, local):
    return max(local[n] for n in names) if names and all(n in local for n in names) else None


def common_result(names, local, traces, opens, cases, delay, bias, scale, keep_details=False):
    code = common_code(names, local)
    row = {"threshold_mV": code, "eligible_count": len(names)}
    if code is None:
        return row
    foregone = extra = Q(0)
    for n in names:
        touch = opens[n]["first_touch_s"]
        observed = discharge(traces[n], touch, code, delay, bias, scale)
        work = observed["earliest_work_Wh"]
        foregone += opens[n]["ideal_work_Wh"] - work
        extra += cases[n]["local_guard"]["earliest_work_Wh"] - work
        if keep_details:
            cases[n]["common_guard"] = observed
    return row | {"binding_traces": sorted(n for n in names if local[n] == code),
        "mean_foregone_uWh": round(foregone * 1_000_000 / len(names)),
        "mean_incremental_uWh": round(extra * 1_000_000 / len(names))}


def study(plan, prior, pin, traces):
    floor, bias = Q(prior["floor_V"]), Q(prior["readout_bias_halfwidth_V"])
    scale = prior["threshold_codes_per_V"]
    base_code = (floor + bias) * scale
    require(base_code.denominator == 1, "bias-only guard on code lattice")
    base_code = base_code.numerator
    roster = base.roster(prior)
    groups = {label: [n for n, g in roster.items() if g == label] for label in sorted(set(roster.values()))}
    opens = {n: opening(t, floor) for n, t in traces.items()}
    eligible = sorted(n for n, r in opens.items() if r["state"] == "in_domain_touch")
    require(eligible, "at least one in-domain observed touch")
    unobserved = sorted(n for n, r in opens.items() if r["state"] == "right_censored")
    below = sorted(n for n, r in opens.items() if r["state"] == "already_below_floor")
    by_delay = {}
    for tag in prior["delay_s"]:
        delay = Q(tag)
        cases, local, missed = {}, {}, []
        for n in eligible:
            touch = opens[n]["first_touch_s"]
            trace = traces[n]
            code = trace.guard(touch, delay, bias, scale)
            row = {"deadline_s": touch - delay, "minimum_threshold_mV": code}
            if code is None:
                missed.append(n)
            else:
                previous = trace.endpoints(code - 1, delay, bias, scale)[1]
                require(previous is None or previous > touch, "sorted millivolt predecessor misses")
                local[n] = code
                row["local_guard"] = discharge(trace, touch, code, delay, bias, scale)
            cases[n] = row
        pooled = common_result(eligible, local, traces, opens, cases, delay, bias, scale, keep_details=True)
        stratified = {label: common_result([n for n in names if n in cases], local, traces, opens, cases, delay, bias, scale)
                      | {"original_count": len(names)} for label, names in groups.items()}
        by_delay[tag] = {"common_on_in_domain_subset": pooled, "too_late_even_at_opening": missed,
                         "cases": cases, "by_model_condition": stratified}

    inverse = {}
    for margin in prior["fixed_additional_guard_mV"]:
        code = base_code + margin
        allowed = {n: opens[n]["first_touch_s"] - traces[n].first(Q(code, scale) - bias) for n in eligible}
        worst = min(allowed.values())
        inverse[str(margin)] = {"threshold_mV": code, "supported_delay_s": worst, "by_trace_supported_delay_s": allowed,
                               "binding_traces": [n for n in eligible if allowed[n] == worst]}
    return {"study": plan["version"], "freeze_sha256": pin, "bias_only_threshold_mV": base_code,
            "raw_openings": opens, "eligible": eligible, "opening_failures": below, "right_censored": unobserved,
            "full_roster_in_domain": len(eligible) == len(traces), "by_delay_s": by_delay, "by_additional_guard_mV": inverse}


def manifest(plan):
    return {"study": plan["version"], "before_first_latency_scores": True,
            "files_sha256": {name: digest(HERE / name) for name in FILES}}


def frozen(plan, pin):
    path = HERE / "freeze.json"
    require(pin == digest(path) and read(path) == manifest(plan), "external pin and unchanged successor method")


def main():
    command = argparse.ArgumentParser(description=__doc__)
    command.add_argument("action", choices=("freeze", "capture", "replay"))
    command.add_argument("--freeze-sha256")
    args = command.parse_args()
    plan = read(HERE / "protocol.json")
    prior = bind(plan)

    def save(path, body):
        data = encode(body)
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
    output = HERE / "results"
    if args.action == "capture":
        output.mkdir()
    save(output / "first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    save(output / "study.json", study(plan, prior, pin, base.load_traces(prior)))
    print(json.dumps({"status": "PASS", "study_sha256": digest(output / "study.json")}))


if __name__ == "__main__":
    main()
