"""Capture and replay the joint terminal-voltage and specific-power study."""

import argparse
from bisect import bisect_left
from collections import defaultdict
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
from statistics import median
import sys


HERE = Path(__file__).resolve().parent
SOURCE = HERE.with_name("stanford-discharge-energy-v1")
FILES = ("README.md", "protocol.json", "run.py", "audit.py", "tests/test_power.py")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(record):
    return (json.dumps(record, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


def read(path):
    return json.loads(path.read_bytes())


def require(condition, label):
    if not condition:
        raise ValueError(label)


def verify_source(plan):
    freeze = SOURCE / "freeze.json"
    require(digest(freeze) == plan["source_freeze_sha256"], "source freeze digest")
    for name, pin in read(freeze)["files_sha256"].items():
        require(digest(SOURCE / name) == pin, f"frozen source file {name}")


def power_grid(plan):
    grid = plan["power_floor_grid_W_per_kg"]
    return list(range(grid["start"], grid["stop"] + 1, grid["step"]))


def services(trace, mass, cutoff, offset, floors):
    """Return pairs of (seconds from opening sample, specific energy)."""
    opening_s, initial_v, initial_i = trace[0]
    initial_v += offset
    minimum = -(initial_v * initial_i / mass)
    if initial_v <= cutoff:
        return [[0.0, 0.0] for _ in floors]
    lows, energies = [minimum], [0.0]
    for left, right in zip(trace, trace[1:]):
        t0, v0, i0 = left
        t1, v1, i1 = right
        v0, v1 = v0 + offset, v1 + offset
        minimum = max(minimum, -(v1 * i1 / mass))
        lows.append(minimum)
        energies.append(energies[-1] + source_interval(t1 - t0, v0, i0, v1, i1) / mass)
        if v1 <= cutoff:
            break
    else:
        raise ValueError("voltage stop is outside the recorded trace")

    result = []
    last = len(lows) - 1
    for floor in floors:
        stop = min(last, bisect_left(lows, -floor))
        if stop == 0:
            result.append([0.0, 0.0])
            continue
        t0, v0, i0 = trace[stop - 1]
        t1, v1, i1 = trace[stop]
        v0, v1 = v0 + offset, v1 + offset
        dv, di = v1 - v0, i1 - i0
        lo, hi = 0.0, 1.0
        if v1 * i1 / mass <= floor:
            for _ in range(52):
                mid = (lo + hi) / 2
                if (v0 + mid * dv) * (i0 + mid * di) / mass <= floor:
                    hi = mid
                else:
                    lo = mid
        if v1 <= cutoff:
            hi = min(hi, (cutoff - v0) / dv)
        duration = (t1 - t0) * hi
        energy = energies[stop - 1] + source_interval(duration, v0, i0, v0 + hi * dv, i0 + hi * di) / mass
        result.append([t0 - opening_s + duration, energy])
    return result


def source_interval(seconds, v0, i0, v1, i1):
    """Use the original linear-channel power quadrature."""
    return seconds * (2 * v0 * i0 + v0 * i1 + v1 * i0 + 2 * v1 * i1) / 21600


def summarize(cases, identities, floors, margin):
    cells = defaultdict(list)
    for name, (model, cell, temp, rate) in sorted(identities.items()):
        cells[temp, model, cell].append(cases[name])
    groups = defaultdict(list)
    for (temp, model, _), runs in sorted(cells.items()):
        require(len(runs) == 2, "both fixed rates per cell")
        groups[temp, model].append([
            [max(run[offset][index][1] for run in runs) for offset in range(3)]
            for index in range(len(floors))
        ])
    temperatures = sorted({temp for temp, _ in groups})
    models = sorted({model for _, model in groups})
    summary = {}
    for temp in temperatures:
        point = []
        for index in range(len(floors)):
            group = {}
            for model in models:
                lower, nominal, upper = zip(*(cell[index] for cell in groups[temp, model]))
                group[model] = {
                    "minimum_lower": min(lower), "median_nominal": median(nominal),
                    "maximum_upper": max(upper), "positive_lower": sum(value > 0 for value in lower),
                    "positive_upper": sum(value > 0 for value in upper),
                }
            point.append(group)
        summary[temp] = {
            "points": point,
            "point_leads": [leads(row, row, margin) for row in point],
            "interval_leads": [leads(right, left, margin) for left, right in zip(point, point[1:])],
        }
    return summary


def leads(leader, follower, margin):
    return [[a, b] for a, b in permutations(sorted(leader), 2)
            if leader[a]["minimum_lower"] - follower[b]["maximum_upper"] > margin]


def run(plan, pin):
    sys.path.insert(0, str(SOURCE))
    import study as source
    sys.path.pop(0)
    traces = source.read_traces()
    identities = source.expected_experiments()
    floors = power_grid(plan)
    offsets = plan["voltage_offsets_V"]
    cases = {}
    for name, trace in sorted(traces.items()):
        model, _, _, rate = identities[name]
        specification = source.PROTOCOL["models"][model]
        require(min(v for _, v, _ in trace) + min(offsets) > 0, f"positive offset voltage in {name}")
        gaps = [b[0] - a[0] for a, b in zip(trace, trace[1:])]
        require(len(gaps) > 0 and 0 < min(gaps) <= max(gaps) <= source.PROTOCOL["maximum_check_gap_s"],
                f"valid sample intervals in {name}")
        current = sum(h * (a[2] + b[2]) / 2 for h, a, b in zip(gaps, trace, trace[1:])) / sum(gaps)
        deviation = abs(current / (rate * specification["nominal_ah"]) - 1)
        require(deviation <= source.PROTOCOL["maximum_mean_current_deviation_fraction"],
                f"measured current matches source validation in {name}")
        cases[name] = [services(trace, specification["listed_mass_kg"], plan["cutoff_V"], offset, floors)
                       for offset in offsets]
    return {"study": plan["study"], "freeze_sha256": pin, "power_floors_W_per_kg": floors,
            "voltage_offsets_V": offsets, "samples": sum(map(len, traces.values())),
            "case_fields": ["duration_s", "energy_Wh_per_kg"], "cases": cases,
            "summary": summarize(cases, identities, floors, plan["comparison_margin_Wh_per_kg"])}


def manifest(plan):
    return {"study": plan["study"], "before_first_joint_power_floor_outcome": True,
            "files_sha256": {name: digest(HERE / name) for name in FILES}}


def verify_freeze(plan, pin):
    freeze = HERE / "freeze.json"
    require(digest(freeze) == pin and read(freeze) == manifest(plan), "external pin and frozen study files")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    verify_source(plan)
    if args.action == "freeze":
        freeze = HERE / "freeze.json"
        with freeze.open("xb") as stream:
            stream.write(encode(manifest(plan)))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    verify_freeze(plan, pin)
    target = HERE / "results"
    marker = target / "first-attempt.json"
    result = target / "study.json"
    attempt = encode({"exclusive": True, "study": plan["study"], "freeze_sha256": pin})
    if args.action == "capture":
        target.mkdir()
        with marker.open("xb") as stream:
            stream.write(attempt)
        with result.open("xb") as stream:
            stream.write(encode(run(plan, pin)))
    else:
        require(marker.read_bytes() == attempt, "unchanged exclusive first attempt marker")
        require(result.read_bytes() == encode(run(plan, pin)), "byte-identical study replay")
    print(json.dumps({"status": "PASS", "study_sha256": digest(result)}))


if __name__ == "__main__":
    main()
