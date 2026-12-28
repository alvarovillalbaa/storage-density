"""Bracket the Hakadi timing transition on a finer radius grid."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("hakadi-charge-2c-jitter-allowance-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/hakadi-charge-2c-jitter-allowance-verification.json"
FREEZE = HERE / "freeze.json"
STUDY = HERE / "results/study.json"

sys.path.insert(0, str(PARENT))
import run_jitter_allowance as parent
from run_jitter_allowance import Cover, claim, digest, emit, need, read, reconstruct


def bind():
    plan = read(HERE / "protocol.json")
    proof = read(RECEIPT)
    pin = plan["jitter_allowance_verification_sha256"]
    need(pin == digest(RECEIPT) and proof["exact_replay"] and proof["gitless"] and
         proof["status"] == proof["independent_audit"]["status"] == "PASS", "verified allowance frontier")
    sources = proof["files_sha256_from_research_root"] | {str(RECEIPT.relative_to(ROOT)): pin}
    solar_bindings = {
        "solar-capture/docs/results/2026/12-03/pv-hakadi-charge-threshold-verification.json",
        "solar-capture/successors/pv-hakadi-charge-threshold-v1/results/study.json",
    }
    for path, want in sources.items():
        src = ROOT/path
        need(src.resolve() == src and (src.is_relative_to(OWNER) or path in solar_bindings) and digest(src) == want,
             "confined pinned sources")
    old, inputs, origin, _, _, frozen = parent.bind()
    need(digest(parent.FREEZE) == proof["freeze_sha256"] and read(parent.FREEZE) == frozen
         and digest(parent.STUDY) == proof["study_sha256"], "same frozen allowance frontier")
    need(plan["count"] == old["count"] == origin["count"] and plan["allowance_corners_mAh"] == [149, 150]
         and Q(plan["allowance_tick_mAh"]) == 1 and plan["endpoint_allowance_tick_mAh"] == old["allowance_tick_mAh"],
         "same traces, power roles and registered allowance corners")
    files = ("README.md", "protocol.json", "run_jitter_transition.py")
    freeze = {"study": plan["study"], "source_sha256": sources, "files_sha256": {n: digest(HERE/n) for n in files}}
    return plan, inputs, origin, read(parent.STUDY), freeze


def starts(witness):
    return tuple(Q(w["nominal_start_ms"]) for w in witness["windows"])


def evaluate(plan, traces, coordinates, tolerance, source, base, reserve, literal):
    radius_step = Q(plan["radius_tick_ms"])
    allowance_step = Q(plan["endpoint_allowance_tick_mAh"])
    low, high = plan["radius_ticks_bracket"]
    tight, loose = plan["allowance_corners_mAh"]
    n, cap = plan["count"], plan["cap_ticks"]
    rows = {(Q(r["radius_ms"]), r["power_role"]): r for r in source["cases"] if r["cap_ticks"] == cap}
    left = rows[low*radius_step, "dispatch_with_reserve"]
    right = rows[high*radius_step, "dispatch"]
    need(left["first_attained_allowance_ticks"]*allowance_step <= tight
         and right["last_excluded_allowance_ticks"]*allowance_step >= loose,
         "inherited endpoints qualify and exclude the two corners")
    seeds = {starts(r["witness"]) for r in rows.values() if Q(r["radius_ms"]) >= low*radius_step}
    cover = Cover(plan, traces, coordinates, cap, base/n, tolerance, literal)
    probes = {}

    def allowance(point, configuration):
        at = point*radius_step
        first = configuration.solve(at, base/n, sorted(seeds))
        seeds.add(starts(first["witness"]))
        transfer = first["witness"]["pair_minimum_mean_power_W"][0]*n >= base+reserve
        second = first if transfer else configuration.solve(at, (base+reserve)/n, sorted(seeds))
        seeds.add(starts(second["witness"]))
        return {"radius_ticks": point, "radius_ms": at, "base": first, "reserve": second,
                "reserve_transfer": transfer}

    def classify(row, budget):
        if row["first_attained_allowance_ticks"] <= budget:
            return "attained"
        if row["last_excluded_allowance_ticks"] >= budget:
            return "excluded"
        return "unresolved"

    def bounds(role, budget):
        a, b = low, high
        while b-a > 1:
            mid = (a+b)//2
            if mid not in probes:
                probes[mid] = allowance(mid, cover)
            verdict = classify(probes[mid][role], budget)
            if verdict == "attained":
                a = mid
            elif verdict == "excluded":
                b = mid
            else:
                break
        return {"last_attained_radius_ticks": a, "first_excluded_radius_ticks": b,
                "grid_maximum_closed": b == a+1}

    tight_case, loose_case = bounds("reserve", tight), bounds("base", loose)
    minimum = tight_case["last_attained_radius_ticks"]
    maximum = loose_case["first_excluded_radius_ticks"]
    need(minimum < maximum, "nested corner radii")
    endpoint_plan = plan | {"allowance_tick_mAh": plan["endpoint_allowance_tick_mAh"]}
    fine = Cover(endpoint_plan, traces, coordinates, cap, base/n, tolerance, literal)
    feasible = allowance(minimum, fine)
    excluded = allowance(maximum, fine)
    need(feasible["reserve"]["first_attained_allowance_ticks"]*allowance_step <= tight
         and excluded["base"]["last_excluded_allowance_ticks"]*allowance_step >= loose,
         "fine endpoint allowances support the two bounds")
    peak = max(w["worst_peak_voltage_ticks"] for w in feasible["reserve"]["witness"]["windows"])
    return {"tight_corner": tight_case, "loose_corner": loose_case, "probes": list(probes.values()),
            "last_attained_throughout": feasible, "first_excluded_throughout": excluded,
            "grid_maximum_closed_throughout": maximum == minimum+1,
            "certified_cap_interval_ticks": [peak, cap]}


def build(plan, inputs, origin, old, marker, literal=False):
    traces, coordinates, tolerance = reconstruct(inputs, origin, literal)
    base, reserve = Q(origin["base_pack_terminal_requirement_W"]), Q(origin["reserve_W"])
    result = evaluate(plan, traces, coordinates, tolerance, old, base, reserve, literal)
    fields = ("charge_window_ms", "quarter_ms", "voltage_tick_V", "current_bias_bound_A", "voltage_bias_bound_V", "tolerance_A",
              "base_pack_terminal_requirement_W", "reserve_W", "post_2c_samples", "preceding_discharge_label_C")
    scope = ("count", "cap_ticks", "radius_tick_ms", "allowance_corners_mAh", "allowance_tick_mAh", "endpoint_allowance_tick_mAh")
    return marker | {k: origin[k] for k in fields} | {k: plan[k] for k in scope} | result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not STUDY.parent.exists(), "fresh timing transition")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned timing-transition method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first = STUDY.with_name("first-attempt.json")
    if args.action == "capture":
        STUDY.parent.mkdir()
        claim(first, marker)
        claim(STUDY, build(*inputs, marker))
        print(digest(STUDY))
        return
    need(read(first) == marker and digest(STUDY) == args.study_sha256, "pinned timing-transition result")
    result = build(*inputs, marker, literal=args.action == "audit")
    need(emit(result) == STUDY.read_bytes(), "same fine radius and endpoint allowances")
    if args.action == "audit":
        sys.stdout.buffer.write(emit({"status": "PASS", "study_sha256": args.study_sha256,
                                    "post_2c_samples": result["post_2c_samples"], "probes": len(result["probes"]),
                                    "grid_maximum_closed_throughout": result["grid_maximum_closed_throughout"],
                                    "tight_corner": result["tight_corner"], "loose_corner": result["loose_corner"]}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
