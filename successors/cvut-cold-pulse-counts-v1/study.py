"""Bound deadline-specific pulse service using reported chamber counts."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
FREEZE = HERE / "freeze.json"
METHOD = ("README.md", "source.json", "protocol.json", "study.py", "audit.py")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(data):
    return (json.dumps(data, sort_keys=True, default=str, separators=(",", ":")) + "\n").encode()


def claim(path, data):
    with path.open("xb") as stream:
        stream.write(encode(data))


def inputs():
    plan, source = (read(HERE / f) for f in ("protocol.json", "source.json"))
    rows = source["rows"]
    keys = {(r["temperature_C"], r["configuration"]) for r in rows}
    check(len(rows) == len(keys) and keys == set(product(plan["temperature_C"], plan["configuration"])),
          "unique and complete matrix of textual source cases")
    check(len({r["file"] for r in rows}) == len(rows) and all(0 <= r["count"][0] <= r["count"][1] for r in rows),
          "unique workbooks and valid count intervals")
    freeze = {"study": plan["study"], "files_sha256": {f: digest(HERE / f) for f in METHOD}}
    return plan, source, freeze


def admit(freeze, pin):
    check(pin == digest(FREEZE) and read(FREEZE) == freeze, "externally pinned first-capture method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def first_capture(marker, pin):
    target = OUT / "study.json"
    check(read(OUT / "first-attempt.json") == marker and digest(target) == pin, "pinned original report")
    return read(target)


def change(moment, comparator):
    return moment[0] - comparator[1], moment[1] - comparator[0]


def frontier(counts, names, temperatures, slots):
    clipped = {temperature: {name: tuple(min(slots, k) for k in counts[temperature, name])
                             for name in names} for temperature in temperatures}
    cold, mild = (clipped[t] for t in temperatures)
    lead = names[-1]
    comparisons = {}
    for name in names[:-1]:
        cold_delta = change(cold[name], cold[lead])
        mild_delta = change(mild[name], mild[lead])
        check(mild_delta[0] == mild_delta[1] and cold_delta[1] <= 0, "registered complete mild row and cold boundary")
        baseline = mild_delta[0]
        sodium_below = Q(baseline, baseline - cold_delta[0]) if baseline > 0 else None
        lead_interval = None
        if cold_delta[1] < 0:
            lower = Q(0) if baseline < 0 else Q(baseline, baseline - cold_delta[1])
            lead_interval = {"lower_cold_weight": lower, "includes_lower": baseline < 0}
        comparisons[name] = {"at_minus_15_C": cold_delta, "at_minus_5_C": mild_delta,
                             "sodium_strictly_ahead_below_cold_weight": sodium_below,
                             "lead_strict_weight_interval": lead_interval}
    return {"slots": slots, "completed_pulses": {str(t): clipped[t] for t in temperatures},
            "minimum_across_both_temperatures": {name: tuple(min(a, b) for a, b in zip(cold[name], mild[name], strict=True))
                                                  for name in names},
            "relative_to_lead": comparisons}


def evaluate(plan, source, marker):
    counts = {(r["temperature_C"], r["configuration"]): r["count"] for r in source["rows"]}
    limit = max(k[1] for k in counts.values())
    first = source["initial_rest_s"] + source["configured_pulse_s"]
    period = source["between_pulses_rest_s"] + source["configured_pulse_s"]
    schedule = [first + period*i for i in range(limit)]
    frontier_rows = [frontier(counts, plan["configuration"], plan["temperature_C"], k)
                     for k in range(limit+1)]
    deadlines = [{"deadline_s": time, "frontier_slots": max(0, min(limit, 1+(time-first)//period))}
                 for time in plan["deadline_landmarks_s"]]
    relevant = [r for r in frontier_rows if r["relative_to_lead"]["sodium_16V"]["sodium_strictly_ahead_below_cold_weight"]
                is not None]
    first_gain = relevant[0]["slots"]
    return marker | {"completion_s": schedule, "deadline_frontier": frontier_rows, "deadline_landmarks": deadlines,
                     "earliest_mild_sodium_16V_gain": {"slots": first_gain, "deadline_s": schedule[first_gain-1]},
                     "commanded_Ah_per_full_pulse": Q(source["configured_current_A"] * source["configured_pulse_s"], 3600)}


def options(is_study):
    parser = argparse.ArgumentParser(description=__doc__)
    if is_study:
        parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    return parser.parse_args()


def main():
    args = options(True)
    plan, source, freeze = inputs()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
        claim(OUT / "study.json", evaluate(plan, source, marker))
    else:
        check(encode(first_capture(marker, args.study_sha256)) == encode(evaluate(plan, source, marker)),
              "exact byte-for-byte replay")
    print(digest(OUT / "study.json"))


if __name__ == "__main__":
    main()
