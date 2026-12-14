"""Certify independent start-offset radii on the post-2C charge traces."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PREVIOUS = HERE.with_name("hakadi-charge-2c-count-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-count-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PREVIOUS))
import run_2c_count as prior
from run_2c_count import I_SCALE, claim, digest, downward_traces, emit, local_trace, need, read
from run_start_jitter import scan


def bind():
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["count_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["exact_replay"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS",
         "verified fixed-start count study")
    sources = receipt["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    for path, expected in sources.items():
        src = ROOT / path
        need(src.resolve() == src and src.is_relative_to(ROOT) and digest(src) == expected, "confined verified input")
    _, solver, inputs, _, method = prior.bind()
    before = PREVIOUS / "results/study.json"
    need(digest(before) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == method, "same fixed-start count results")
    names = ("protocol.json", "README.md", "run_2c_jitter.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, solver, inputs, read(before), freeze


def build(plan, solver, inputs, before, marker, literal=False):
    tick = Q(before["voltage_tick_V"])
    bias_v = Q(before["voltage_bias_bound_V"])
    bias_i = Q(before["current_bias_bound_A"])
    tolerance = Q(before["tolerance_A"])-2*bias_i
    floor = Q(before["base_pack_terminal_requirement_W"])+Q(before["reserve_W"])
    need(2*bias_v == tick and tolerance > 0, "same cap translation and nominal quarter tolerance")
    archive = downward_traces(inputs, bias_v/tick, bias_i*I_SCALE, literal)
    indexes = [row["trace_index"] for row in before["archive"]]
    need([archive[i].cell for i in indexes] == [1, 2], "same ordered archive windows")
    traces = [local_trace(archive[i], j) for j, i in enumerate(indexes)]
    need(sum(len(trace.points) for trace in archive) == before["source_samples"]
         and sum(len(trace.points) for trace in traces) == before["post_2c_samples"]
         and all(t.model.window == before["charge_window_ms"] for t in traces), "same samples and window")
    rows = []
    for case in plan["cases"]:
        n, cap = case["count"], Q(case["cap_ticks"])
        original = next(row for row in before["cases"] if row["cap_ticks"] == case["seed_cap_ticks"])
        base_count = original["first_attained_count"]
        need(original["minimum_closed"] and n >= base_count, "fixed-start count anchor")
        seed_row = next(p for p in original["probes"] if p["count"] == base_count)
        need(seed_row["status"] == "witness" and max(Q(w["worst_peak_voltage_ticks"]) for w in seed_row["witness"]) <= cap,
             "seed windows meet the new cap at zero offset")
        seed = tuple((w["trace_index"], Q(w["start_ms"])) for w in seed_row["witness"])
        target = floor/n
        proof = scan(solver, traces, cap-1, target, tolerance, seed, literal)
        rows.append({"count": n, "cap_ticks": cap, "seed_cap_ticks": case["seed_cap_ticks"],
                     "seed_count": base_count, "required_pair_W": target, **proof})
        print(f"Checked {n} strings at {cap} ticks: radius tick bounds "
              f"{proof['attained_radius_ticks']}, {proof['excluded_radius_ticks']}", file=sys.stderr, flush=True)
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V",
              "tolerance_A", "base_pack_terminal_requirement_W", "reserve_W", "preceding_discharge_label_C",
              "post_2c_samples")
    return marker | {k: before[k] for k in fields} | {"radius_tick_ms": solver["radius_tick_ms"],
                     "maximum_radius_ticks": solver["maximum_radius_ticks"], "archive": before["archive"],
                     "cases": rows}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh post-2C start-offset study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned post-2C start-offset method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned post-2C start-offset result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == study.read_bytes(), "same post-2C radius brackets and witnesses")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                      "cases_checked": len(result["cases"]), "post_2c_samples": result["post_2c_samples"],
                                      "closed_maximum_radii": sum(r["grid_maximum_closed"] for r in result["cases"]),
                                      "radius_probes": sum(len(r["probes"]) for r in result["cases"])}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
