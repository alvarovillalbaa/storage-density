"""Use the archived voltage screen to bracket three parallel string counts."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = HERE.with_name("hakadi-charge-voltage-ceiling-v1")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_charge_ceiling as parent
from run_charge_ceiling import Envelope, Rolling, allowed_starts, claim, classify, digest, emit, need, phase, read
from audit_charge_ceiling import Quadrature, literal_starts, source_phase


def bind():
    plan = read(HERE / "protocol.json")
    *inputs, previous = parent.bind()
    before = parent.OUT / "study.json"
    need(digest(parent.FREEZE) == plan["ceiling_freeze_sha256"] and read(parent.FREEZE) == previous
         and digest(before) == plan["ceiling_study_sha256"] and read(parent.OUT / "first-attempt.json") == {
             "study": previous["study"], "freeze_sha256": plan["ceiling_freeze_sha256"]}, "same voltage-ceiling first capture")
    sources = previous["source_sha256"] | {str((PARENT / n).relative_to(ROOT)): h for n, h in previous["files_sha256"].items()}
    sources.update({str(p.relative_to(ROOT)): digest(p) for p in (parent.FREEZE, before, parent.OUT / "first-attempt.json")})
    method = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {p: digest(HERE / p) for p in ("README.md", "protocol.json", "run_charge_sizing.py")}}
    return plan, inputs, read(before), method


def evaluate(plan, inputs, prior, marker, literal=False):
    p, rq, entries, dispatch, _ = inputs
    traces = []
    model = Quadrature if literal else Rolling
    allowed = literal_starts if literal else allowed_starts
    samples = maximum_voltage = 0
    for entry in entries:
        points = [(t, v, i) for _, t, v, i in source_phase(entry, rq["selection"])] if literal else phase(entry, rq)[0]
        samples += len(points)
        maximum_voltage = max(maximum_voltage, max(v for _, v, _ in points))
        traces.append((points, Envelope(model(points, rq["window_ms"], rq["maximum_observed_gap_ms"]), p["block_size"])))
    need(prior["last_excluded_voltage_ticks"] >= maximum_voltage and prior["first_admitted_voltage_ticks"] is None,
         "the verified exclusion covers every observed voltage")
    rating = Q(dispatch["witness"]["charge_AC_mW"]) / 1000
    target = Q(prior["required_terminal_W_per_string"]) * dispatch["strings"]
    efficiency = target / rating
    need(efficiency == Q(9, 10), "inherited terminal conversion")
    probes = {}

    def at(v):
        if v not in probes:
            cell = {1: [], 2: []}
            for entry, (points, envelope) in zip(entries, traces, strict=True):
                bound = envelope.at(allowed(points, v, rq["window_ms"]))
                if bound is not None:
                    cell[entry["cell"]].append((bound, entry["name"]))
            need(all(cell.values()), "both archived cell phases admit windows")
            best = [max(group, key=lambda x: (x[0][0], x[1])) for group in cell.values()]
            pair = [sum(w[0][0] for w in best), sum(max(w[0][1] for w in group) for group in cell.values())]
            probes[v] = {"pair_power_enclosure_W": pair,
                         "attaining_windows": [{"file": name, "start_ms": bounds[2], "cell_power_W": bounds[0]}
                                               for bounds, name in best]}
        return probes[v]["pair_power_enclosure_W"]

    v_max = prior["last_excluded_voltage_ticks"]
    full = at(v_max)
    need(full == list(map(Q, prior["curves"][str(v_max)]["pair_power_enclosure_W"])), "same unrestricted envelope")
    ac_upper = full[1]*dispatch["strings"]/efficiency
    brackets = {}
    for n in plan["parallel_string_counts"]:
        requirement = target / n
        checkpoints = [(int(v), classify(list(map(Q, row["pair_power_enclosure_W"])), requirement))
                       for v, row in prior["curves"].items() if row["pair_power_enclosure_W"]]
        low = max(v for v, choice in checkpoints if choice == "excluded")
        high = min(v for v, choice in checkpoints if choice == "independent_windows_reach_requirement")
        need(classify(at(low), requirement) == "excluded" and
             classify(at(high), requirement) == "independent_windows_reach_requirement", "same initial sizing bracket")
        while high - low > 1:
            mid = (low + high)//2
            status = classify(at(mid), requirement)
            if status == "excluded":
                low = mid
            elif status == "independent_windows_reach_requirement":
                high = mid
            else:
                # The two neighboring ticks still give a rigorous enclosure if the middle is ambiguous.
                a, b = max(low, mid-1), min(high, mid+1)
                if classify(at(a), requirement) == "excluded":
                    low = a
                if classify(at(b), requirement) == "independent_windows_reach_requirement":
                    high = b
                break
        brackets[str(n)] = {"required_terminal_W_per_string": requirement,
                            "last_excluded_voltage_ticks": low, "first_admitted_voltage_ticks": high}
    return (marker | {"voltage_tick_V": p["voltage_tick_V"], "max_observed_voltage_ticks": maximum_voltage,
                      "unrestricted_pair_power_enclosure_W": full, "minimum_dispatch_charge_AC_W": rating,
                      "str79_charge_AC_upper_W": ac_upper, "str79_charge_AC_deficit_lower_W": rating-ac_upper,
                      "voltage_brackets": brackets, "probes": {str(v): probes[v] for v in sorted(probes)}},
            {"status": "PASS", "charge_samples_checked": samples, "sizing_brackets_checked": len(brackets),
             "independent_voltage_probes_checked": len(probes)})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        need(not OUT.exists(), "fresh voltage-sizing study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned voltage-sizing method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        value, _ = evaluate(*inputs, marker)
        claim(study, value)
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned voltage-sizing result")
    value, audit = evaluate(*inputs, marker, literal=args.action == "audit")
    need(emit(value) == study.read_bytes(), "same frozen sizing thresholds")
    if args.action == "audit":
        sys.stdout.buffer.write(emit(audit | {"study_sha256": args.study_sha256}))
    else:
        print(args.study_sha256)


if __name__ == "__main__":
    main()
