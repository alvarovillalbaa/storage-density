"""Find the minimum string count using only post-2C archive recharge."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-history-v1.0.1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-history-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PREVIOUS))
import run_charge_history as prior
from run_charge_history import I_SCALE, claim, digest, downward_traces, emit, local_trace, need, read, zero_radius
from run_start_jitter import RollingVoltage, literal_max_voltage


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["history_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified history results")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected, "confined verified input")
    _, parent_solver, inputs, _, method = prior.bind()
    before = PREVIOUS / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method, "same history-restricted results")
    names = ("protocol.json", "README.md", "run_2c_count.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, parent_solver, inputs, read(before), freeze


def search(plan, solver, traces, cap, floor, initial_excluded, literal):
    probes = []
    voltage = [RollingVoltage(trace, literal) for trace in traces]
    ceiling = plan["maximum_count"]
    need(0 < initial_excluded <= ceiling, "inherited boundary inside count search")

    def probe(n):
        trial = zero_radius(solver, traces, cap-1, floor/n, literal)
        if trial["status"] == "witness":
            witness = trial["witness"]
            need([w["trace_index"] for w in witness] == [0, 1], "ordered post-2C witnesses")
            for i, row in enumerate(witness):
                start = Q(row["start_ms"])
                peak = voltage[i].peak(start)
                need(peak <= cap-1, "biased voltage limit for the full charge window")
                if literal:
                    need(peak == literal_max_voltage(traces[i].points, start, start+traces[i].model.window),
                         "separate exact voltage maximum")
                row["worst_peak_voltage_ticks"] = peak+1
            trial["witness_pack_power_lower_W"] = n*sum(w["mean_terminal_power_W"] for w in witness)
            need(trial["witness_pack_power_lower_W"] >= floor, "attaining count supplies the reserve")
        probes.append({"count": n, **trial})
        print(f"Checked {n} strings at {cap} ticks: {trial['status']}", file=sys.stderr, flush=True)
        return trial["status"]

    low, high = initial_excluded, None
    step = 1
    while low < ceiling:
        n = min(initial_excluded+step, ceiling)
        status = probe(n)
        if status == "witness":
            high = n
            break
        if status == "excluded":
            low = n
        if n == ceiling:
            break
        step *= 2
    while high is not None and high-low > 1:
        mid = (low+high)//2
        earlier = next((p["status"] for p in probes if p["count"] == mid), None)
        status = probe(mid) if earlier is None else earlier
        if status == "unresolved":
            break
        if status == "excluded":
            low = mid
        else:
            high = mid
    return {"last_excluded_count": low, "first_attained_count": high, "minimum_closed": high == low+1,
            "probes": sorted(probes, key=lambda p:p["count"])}


def build(plan, parent_solver, inputs, before, marker, literal=False):
    tick = Q(before["voltage_tick_V"])
    bias_v = Q(before["voltage_bias_bound_V"])
    bias_i = Q(before["current_bias_bound_A"])
    gap = Q(before["tolerance_A"])-2*bias_i
    floor = Q(before["base_pack_terminal_requirement_W"])+Q(before["reserve_W"])
    need(2*bias_v == tick and gap > 0, "same measurement allowances")
    archive = downward_traces(inputs, bias_v/tick, bias_i*I_SCALE, literal)
    need(sum(len(trace.points) for trace in archive) == before["source_samples"], "same archive")
    label = plan["preceding_discharge_label_C"]
    records = sorted((r for r in before["archive"] if r["label_rate_C"] == label), key=lambda r:r["cell"])
    indexes = [r["trace_index"] for r in records]
    need([archive[i].cell for i in indexes] == [1, 2], "one recharge per cell after the same label")
    traces = [local_trace(archive[i], j) for j,i in enumerate(indexes)]
    solver = {"tolerance_A": gap, "target_bracket_width_A": gap,
              "outer_current_units_per_A": parent_solver["outer_current_units_per_A"],
              "maximum_subdivisions_per_case": plan["maximum_subdivisions_per_probe"]}
    caps = plan["cell_caps_ticks_descending"]
    need(caps == sorted(set(caps), reverse=True), "visit caps from broad to narrow")
    cases = []
    for cap in caps:
        parents = [r for r in before["cases"] if r["cap_ticks"] == cap
                   and r["preceding_discharge_labels_C"] == [label, label]]
        need(parents and all(r["status"] == "excluded" and r["excluded_radius_ticks"] == 0
                             and r["archive_trace_indexes"] == indexes for r in parents),
             "inherited fixed-start exclusions")
        prior_excluded = max(r["count"] for r in parents)
        broader = cases[-1]["last_excluded_count"] if cases else 0
        proof = search(plan, solver, traces, cap, floor, max(prior_excluded, broader), literal)
        cases.append({"cap_ticks": cap, "history_excluded_count": prior_excluded,
                      "broader_cap_excluded_count": broader,
                      "power_only_count_lower_bound": max(r["power_only_minimum_count_lower_bound"] for r in parents),
                      **proof})
    inherited = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V",
                 "tolerance_A", "base_pack_terminal_requirement_W", "reserve_W")
    return marker | {k: before[k] for k in inherited} | {"preceding_discharge_label_C": label,
                     "maximum_count": plan["maximum_count"], "archive": records, "source_samples": before["source_samples"],
                     "post_2c_samples": sum(len(trace.points) for trace in traces), "cases": cases}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh post-2C count study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned post-2C count method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned post-2C count result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same post-2C count brackets and witnesses")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "caps_checked": len(result["cases"]), "post_2c_samples": result["post_2c_samples"],
                                      "closed_minima": sum(r["minimum_closed"] for r in result["cases"]),
                                      "count_probes": sum(len(r["probes"]) for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
