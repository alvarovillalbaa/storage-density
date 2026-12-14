"""Freeze, capture and replay the Warwick cutoff certificates."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys

from signs import contrast, energy_window, independent, runs, shared, sign


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("warwick-temperature-rate-v1.0.1")
RECEIPT = OWNER / "docs/results/2026/11-25/warwick-temperature-rate-verification.json"
FILES = ("README.md", "protocol.json", "signs.py", "run.py", "audit.py", "tests/test_signs.py")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":")) + "\n").encode()


def require(condition, context):
    if not condition:
        raise ValueError(context)


def bind(plan, archive):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned Warwick owner verification")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS", "accepted parent study")
    for path, pin in receipt["artifacts_sha256"].items():
        require(digest(OWNER / path) == pin, f"pinned parent evidence {path}")
    for path, pin in load(PARENT / "freeze.json")["files_sha256"].items():
        require(digest(PARENT / path) == pin, f"pinned parent code {path}")
    spec = importlib.util.spec_from_file_location("bound_warwick_transfer", PARENT / "run.py")
    reader = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PARENT))
    try:
        spec.loader.exec_module(reader)
    finally:
        sys.path.pop(0)
    parent_plan = load(PARENT / "protocol.json")
    manifest = load(PARENT / "source-manifest.json")
    reader.bind(archive, manifest)
    require(plan["step_mV"] == 1 and Q(plan["offset_mV"], 1000) == Q(parent_plan["offset_V"]),
            "one-millivolt boundaries and inherited calibration offset")
    return reader, parent_plan, manifest, load(PARENT / "results/study.json")


def role_energy(roles, repeats, points):
    spectrum = {}
    for key, cycles in roles.items():
        curves = list(cycles.values()) if repeats else [cycles[1]]
        spectrum[key] = {mv: tuple(curve[Q(mv, 1000)].work for curve in curves) for mv in points}
    return spectrum


def pairing(cycle_one, repeat_choices, start, stop, offset):
    nominal = {}
    for mv in range(start - offset, stop + offset):
        nominal[mv] = sign(contrast([energy_window(role, mv, mv + 1, min) for role in cycle_one]))
    modes = {"nominal": {}, "shared_offset": {}, "independent_offsets": {}, "independent_offsets_and_repeats": {}}
    for mv in range(start, stop):
        modes["nominal"][mv] = nominal[mv]
        modes["shared_offset"][mv] = shared(nominal, mv, mv + 1, offset)
        modes["independent_offsets"][mv] = independent(cycle_one, mv, mv + 1, offset)
        modes["independent_offsets_and_repeats"][mv] = independent(repeat_choices, mv, mv + 1, offset)
    return modes


def atlas(plan, archive, bound, pin):
    reader, parent_plan, manifest, parent = bound
    start, stop, offset = (plan[key] for key in ("start_mV", "end_mV", "offset_mV"))
    points = range(start - offset, stop + offset + 1)
    roles, samples, ties, changes = reader.source_read(archive, parent_plan, manifest, {Q(v, 1000) for v in points})
    discharges = sum(map(len, roles.values()))
    require(discharges == parent["discharges"] and samples == parent["discharge_samples"]
            and ties == parent["clock_ties"]["count"] and changes == parent["clock_ties"]["voltage_changes"],
            "identical discharge counts and clock ties")
    one = role_energy(roles, False, points)
    either = role_energy(roles, True, points)
    energy = sha256()
    for (cell, temperature), cycles in sorted(roles.items()):
        for cycle, curve in sorted(cycles.items()):
            for mv in points:
                energy.update(f"{cell}|{temperature}|{cycle}|{mv}|{curve[Q(mv, 1000)].work}\n".encode())
    report, anchor_pairs = {}, 0
    for cold in plan["cold_C"]:
        previous = parent["by_cold_C"][str(cold)]
        for label, block in previous.items():
            old = [reader.pair(roles, row["donor"], row["target"], cold, Q(label), Q(offset, 1000))
                   for row in block["rows"]]
            require(json.loads(encode(old)) == block["rows"], f"exact anchor pairs at {cold} C and {label} V")
            anchor_pairs += len(old)
        cases = {}
        for donor, target in product(reader.DONORS, reader.TARGETS):
            keys = ((donor, 25), (donor, cold), (target, 25), (target, cold))
            table = pairing([one[k] for k in keys], [either[k] for k in keys], start, stop, offset)
            cases[f"{donor}/{target}"] = table
        common = {}
        for mode in plan["modes"]:
            shared_states = {}
            for mv in range(start, stop):
                states = {pair[mode][mv] for pair in cases.values()}
                if len(states) == 1:
                    shared_states[mv] = next(iter(states))
                elif {"positive", "negative"} <= states:
                    shared_states[mv] = "opposite_pair_signs"
                else:
                    shared_states[mv] = "varies_by_pair"
            common[mode] = {"widths_mV": Counter(shared_states.values()), "spans_mV": runs({**shared_states, stop: None})}
        report[str(cold)] = {"common": common, "pairings": {
            key: {mode: runs({**cells, stop: None}) for mode, cells in table.items()} for key, table in cases.items()}}
    decision = all({"positive", "negative"} <= row["common"]["nominal"]["widths_mV"].keys() for row in report.values())
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin,
            "primary_criterion_met": decision,
            "endpoint_energy_tape_sha256": energy.hexdigest(),
            "counts": {"source_rows": samples, "discharges": discharges, "tied_timestamps": ties,
                       "tie_voltage_changes": changes, "endpoint_energies": discharges * len(points),
                       "anchor_pairs": anchor_pairs, "pair_bin_classifications": len(report) * 16 * 4 * (stop - start)},
            "cold_C": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE / "protocol.json")
    bound = bind(plan, args.archive)
    freeze = HERE / "freeze.json"
    payload = {"version": plan["version"], "before_first_cutoff_map": True,
               "files_sha256": {name: digest(HERE / name) for name in FILES}}
    if args.action == "freeze":
        with freeze.open("xb") as stream:
            stream.write(encode(payload))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == payload, "external pin and unchanged cutoff map")
    output = HERE / "results"
    if args.action == "capture":
        output.mkdir()

    def retain(name, value):
        path, body = output / name, encode(value)
        if args.action == "capture":
            with path.open("xb") as stream:
                stream.write(body)
        else:
            require(path.read_bytes() == body, f"byte-identical replay {name}")
        return digest(path)

    retain("first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    outcome = atlas(plan, args.archive, bound, pin)
    print(json.dumps({"status": "PASS", "study_sha256": retain("study.json", outcome),
                      "counts": outcome["counts"], "primary_criterion_met": outcome["primary_criterion_met"]}))


if __name__ == "__main__":
    main()
