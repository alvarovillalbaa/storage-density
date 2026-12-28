"""Resolve the pooled start-time radius within each archive history stratum."""

import argparse
from copy import copy
from fractions import Fraction as Q
from itertools import product
from math import ceil
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-start-jitter-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-start-jitter-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PREVIOUS))
import run_start_jitter as prior
from run_start_jitter import I_SCALE, MICRO, allowed_starts, claim, digest, downward_traces, emit, literal_starts, need, read
from run_tolerance import evaluate as zero_radius


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["start_jitter_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified pooled radius results")
    sources = (receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
               | plan["superseded_attempt_sha256_from_workspace"])
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected,
             "confined verified input")
    pooled_plan, inputs, _, method = prior.bind()
    before = PREVIOUS / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method, "same pooled start-offset study")
    names = ("protocol.json", "README.md", "run_charge_history.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, pooled_plan, inputs, read(before), freeze


def power_summary(trace, cap, domain_fn):
    pieces = list(trace.eligible(cap, domain_fn))
    if not pieces:
        return None
    return [Q(max(p.lower for p in pieces), MICRO), Q(max(p.upper for p in pieces), MICRO)]


def local_trace(trace, index):
    if trace.index == index:
        return trace
    result = copy(trace)
    result.index = index
    result.pieces = [p._replace(trace=index) for p in trace.pieces]
    return result


def resolve(plan, pooled_plan, pooled, traces, power, target, tolerance, literal):
    ids = [t.index for t in traces]
    upper = pooled["attained_radius_ticks"]
    excluded = pooled["excluded_radius_ticks"]
    need(pooled["grid_maximum_closed"] and excluded == upper+1, "adjacent pooled grid boundary")
    proof = next(p for p in pooled["probes"] if p["radius_ticks"] == upper)
    need(proof["status"] == "attained", "pooled boundary witness")
    case = {"archive_trace_indexes": ids, "power_only_pair_enclosure_W": None,
            "power_only_minimum_count_lower_bound": None, "attained_radius_ticks": None,
            "excluded_radius_ticks": 0, "grid_maximum_closed": True}
    if any(p is None for p in power):
        return case | {"status": "excluded", "method": "voltage_domains"}
    enclosure = [sum(v) for v in zip(*power, strict=True)]
    floor = pooled["count"]*target
    case |= {"power_only_pair_enclosure_W": enclosure,
             "power_only_minimum_count_lower_bound": ceil(floor/enclosure[1])}
    if enclosure[1] < target:
        return case | {"status": "excluded", "method": "power_only"}
    if [w["trace_index"] for w in proof["witness"]] == ids:
        return case | {"status": "attained", "method": "pooled_boundary_in_stratum",
                       "attained_radius_ticks": upper, "excluded_radius_ticks": excluded,
                       "pooled_witness_probe_radius_ticks": upper}

    local = [local_trace(t, i) for i, t in enumerate(traces)]
    cap = pooled["cap_ticks"]-1
    zero_plan = {"maximum_subdivisions_per_case": plan["zero_radius_subdivisions"],
                 "outer_current_units_per_A": pooled_plan["outer_current_units_per_A"],
                 "target_bracket_width_A": tolerance, "tolerance_A": tolerance}
    zero = zero_radius(zero_plan, local, cap, target, literal)
    if zero["status"] != "witness":
        closed = zero["status"] == "excluded"
        return case | {"status": zero["status"], "method": "quarter_power_at_zero",
                       "grid_maximum_closed": closed, "excluded_radius_ticks": 0 if closed else excluded,
                       "zero_radius_screen": zero}

    seed = tuple((w["trace_index"], Q(w["start_ms"])) for w in zero["witness"])
    need([i for i, _ in seed] == [0, 1], "local witness uses the ordered cell roles")
    restricted_plan = pooled_plan | {"maximum_radius_ticks": upper}
    radius = prior.scan(restricted_plan, local, cap, target, tolerance, seed, literal)
    low = radius["attained_radius_ticks"]
    high = radius["excluded_radius_ticks"]
    high = excluded if high is None else high
    return case | {"status": "attained", "method": "restricted_radius_search",
                   "attained_radius_ticks": low, "excluded_radius_ticks": high,
                   "grid_maximum_closed": high == low+1, "zero_radius_screen": zero, "radius_search": radius}


def build(plan, pooled_plan, inputs, before, marker, literal=False):
    total = Q(before["base_pack_terminal_requirement_W"])
    reserve = Q(before["reserve_W"])
    tick = Q(before["voltage_tick_V"])
    voltage_bias = Q(before["voltage_bias_bound_V"])
    current_bias = Q(before["current_bias_bound_A"])
    tolerance = Q(before["tolerance_A"])-2*current_bias
    need(2*voltage_bias == tick and tolerance > 0, "same bounded measurement biases")
    traces = downward_traces(inputs, voltage_bias/tick, current_bias*I_SCALE, literal)
    samples = sum(len(t.points) for t in traces)
    need(samples == before["source_samples"], "same archive sample count")
    labels = plan["preceding_discharge_labels_C"]
    _, _, entries, _, _ = inputs
    by_label = {(entry["cell"], entry["label_rate_C"]): trace for entry, trace in zip(entries, traces, strict=True)}
    need(set(by_label) == set(product((1, 2), labels)) and len(by_label) == len(traces),
         "one pinned trace per cell and preceding discharge label")
    domain_fn = literal_starts if literal else allowed_starts
    power = {cap: [power_summary(trace, cap-1, domain_fn) for trace in traces]
             for cap in sorted({row["cap_ticks"] for row in before["cases"]})}
    results = []
    for row in before["cases"]:
        n, cap = row["count"], row["cap_ticks"]
        target = (total+reserve)/n
        need(Q(row["required_pair_W"]) == target, "same terminal power floor")
        for a,b in product(labels, repeat=2):
            pair = [by_label[1, a], by_label[2, b]]
            ceilings = [power[cap][trace.index] for trace in pair]
            result = resolve(plan, pooled_plan, row, pair, ceilings, target, tolerance, literal)
            results.append({"count": n, "cap_ticks": cap, "preceding_discharge_labels_C": [a, b],
                            "required_pair_W": target, **result})
        print(f"Checked {n} strings at {cap} ticks: {[r['status'] for r in results[-4:]]}",
              file=sys.stderr, flush=True)
    records = [{"trace_index": trace.index, "cell": trace.cell, "label_rate_C": entry["label_rate_C"],
                "source_name": entry["name"], "samples": len(trace.points)}
               for entry,trace in zip(entries,traces,strict=True)]
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "source_samples", "tolerance_A", "radius_tick_ms",
              "voltage_bias_bound_V", "current_bias_bound_A", "base_pack_terminal_requirement_W", "reserve_W")
    return marker | {k: before[k] for k in fields} | {"archive": records, "cases": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh history study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned history method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned history result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same history-restricted window bounds")
    if args.action == "audit":
        cases = result["cases"]
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "source_samples": result["source_samples"], "cases_checked": len(cases),
                                      "closed_cases": sum(r["grid_maximum_closed"] for r in cases),
                                      "power_only_exclusions": sum(r["method"] == "power_only" for r in cases)}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
