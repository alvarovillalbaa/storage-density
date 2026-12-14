"""Seal and replay the Stanford cold and rate sign atlas."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

from maps import aggregate, common_offset_count, first_crossing, qualifying_range


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-temperature-rate-v1")
WARWICK = HERE.with_name("warwick-cutoff-map-v1")
RECEIPTS = OWNER / "docs/results/2026/11-25"
FILES = ("README.md", "protocol.json", "maps.py", "run.py", "audit.py", "tests/test_maps.py")
ROLES = ("reference", "cold", "high_rate", "combined_target")
MODES = ("nominal", "shared_within_cell", "independent")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def module_from(folder, name, file):
    spec = importlib.util.spec_from_file_location(name, folder / file)
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(folder))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


def bind(plan):
    p = RECEIPTS / "stanford-temperature-rate-verification.json"
    w = RECEIPTS / "warwick-cutoff-map-verification.json"
    require(digest(p) == plan["parent_receipt_sha256"] and digest(w) == plan["sign_method_receipt_sha256"], "pinned source and method")
    receipt, methods = load(p), load(w)
    require(receipt["status"] == methods["status"] == "PASS" and receipt["source"]["doi"] == plan["source_doi"],
            "accepted archive and cutoff code")
    for item, pin in receipt["sha256"].items():
        require(digest(OWNER / item) == pin, f"unchanged parent result {item}")
    for item, pin in load(PARENT / "freeze.json")["files_sha256"].items():
        require(digest(PARENT / item) == pin, f"unchanged parent method {item}")
    require(digest(WARWICK / "freeze.json") == methods["files_sha256"]["successors/warwick-cutoff-map-v1/freeze.json"]
            and digest(WARWICK / "signs.py") == load(WARWICK / "freeze.json")["files_sha256"]["signs.py"],
            "exact reused interval code")
    parent = module_from(PARENT, "bound_stanford_temperature_rate", "run.py")
    original = load(PARENT / "protocol.json")
    require(original["dataset_doi"] == plan["source_doi"] and Q(original["cutoff_offset_V"]) * 1000 == plan["offset_mV"],
            "matching Stanford archive and modeled offset")
    return parent, parent.bind(original), original, load(PARENT / "results/study.json"), module_from(WARWICK, "bound_cutoff_signs", "signs.py")


def anchor(source, records, mv, radius):
    endpoints = [table[mv] for table in source]
    measured = [{"status": state, "stop_Ah": q, "energy_Wh": e} for state, q, e in endpoints]
    require(encode(measured) == encode([{k: row[k] for k in ("status", "stop_Ah", "energy_Wh")}
                                       for row in records["source_corners"]]), "exact parent charge and energy")
    ref, cold, fast, actual = (row[2] for row in endpoints)
    point = None if None in (ref, cold, fast, actual) or not ref else actual - cold * fast / ref
    require(encode(point) == encode(records["scalar"].get("actual_minus_multiplicative_Wh")), "exact parent nominal residual")
    low = [table[mv + radius][2] for table in source]
    high = [table[mv - radius][2] for table in source]
    band = None if None in (*low, *high) or not low[0] else [low[3] - high[1] * high[2] / low[0],
                                                            high[3] - low[1] * low[2] / high[0]]
    require(encode(band) == encode(records["offset_sensitivity"].get("actual_minus_multiplicative_Wh")), "exact parent independent-offset extrema")
    return {"nominal": point is not None and point < 0, "independent": band is not None and band[1] < 0}


def classify(sources, first, stop, radius, signs):
    expanded = {}
    for mv in range(first - radius, stop + radius):
        expanded[mv] = signs.sign(signs.contrast([signs.energy_window(role, mv, mv + 1, min) for role in sources]))
    nominal = {v: expanded[v] for v in range(first, stop)}
    shared = {v: signs.shared(expanded, v, v + 1, radius) for v in range(first, stop)}
    separate = {v: signs.independent(sources, v, v + 1, radius) for v in range(first, stop)}
    return {"nominal": nominal, "shared_within_cell": shared, "independent": separate}, expanded


def summarize(first, stop, radius, panels, expanded, signs):
    cuts = range(first, stop)
    groups = {"all": list(panels), **{m: [cell for cell in panels if cell[0] == m] for m in sorted({k[0] for k in panels})}}
    summary = {}
    for label, keys in groups.items():
        scores = {mode: aggregate([panels[key][mode] for key in keys], cuts) for mode in MODES}
        nominal_counts = aggregate([expanded[key] for key in keys], range(first - radius, stop + radius))
        scores["single_offset_all_cells_lower_bound"] = common_offset_count(nominal_counts, cuts, radius)
        summary[label] = {mode: signs.runs({**record, stop: None}) for mode, record in scores.items()}
    return summary


def calculate(plan, bound, pin):
    parent, ancestors, old_plan, accepted, signs = bound
    curves, _ = parent.profiles(*ancestors[:2])
    first, stop = plan["nominal_cutoff_mV"]
    radius = plan["offset_mV"]
    levels = range(first - radius, stop + radius + 1)
    role_keys = [tuple(old_plan["roles"][key]) for key in ROLES]
    anchors = {mv: {(row["model"], row["cell"]): row for row in section["rows"]}
               for voltage, section in accepted["cutoffs_V"].items() for mv in (int(Q(voltage) * 1000),)}
    tape = sha256()
    panels, expanded, counted, archived = {}, {}, {}, 0
    for key, discharges in sorted(curves.items()):
        traces = [first_crossing(discharges[corner], levels) for corner in role_keys]
        for role, table in zip(ROLES, traces, strict=True):
            for mv, point in table.items():
                tape.update(encode([*key, role, mv, *point]))
        for mv, entries in anchors.items():
            eligible = anchor(traces, entries[key], mv, radius)
            result = counted.setdefault(str(mv), {"nominal": 0, "independent": 0})
            for name, positive in eligible.items():
                result[name] += positive
            archived += 1
        energies = [{mv: (row[2],) for mv, row in profile.items()} for profile in traces]
        panels[key], expanded[key] = classify(energies, first, stop, radius, signs)
    scores = summarize(first, stop, radius, panels, expanded, signs)
    minimum = plan["minimum_robust_cells"]
    independent = aggregate([p["independent"] for p in panels.values()], range(first, stop))
    a, b = plan["primary_mV"]
    core = qualifying_range(independent, minimum, 3000)

    def fixed_cells(left, right):
        return [list(key) for key, table in panels.items() if all(table["independent"][i] == "positive" for i in range(left, right))]

    decision = min(independent[i] for i in range(a, b))
    fixed = fixed_cells(a, b)
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin,
            "source_counts": accepted["source_counts"], "anchor_cell_comparisons": archived,
            "exact_anchor_positive_counts": counted, "endpoint_tape_sha256": tape.hexdigest(),
            "cases": {f"{m}/{c}": {mode: signs.runs({**row, stop: None}) for mode, row in table.items()}
                      for (m, c), table in panels.items()}, "cohort_positive_count_spans_mV": scores,
            "primary": {"criterion_met": decision >= minimum, "minimum_certified_cells": decision,
                        "fixed_cells_on_primary_range": fixed, "core_mV_including_3000": core,
                        "fixed_cells_across_core": fixed_cells(*core) if core else []}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE / "protocol.json")
    bound = bind(plan)
    freeze = HERE / "freeze.json"
    payload = {"version": plan["version"], "before_first_continuous_sign_scoring": True,
               "files_sha256": {name: digest(HERE / name) for name in FILES}}
    if args.action == "freeze":
        with freeze.open("xb") as f:
            f.write(encode(payload))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == payload, "external freeze pin and unchanged sign method")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()

    def retain(name, record):
        path, body = out / name, encode(record)
        if args.action == "capture":
            with path.open("xb") as f:
                f.write(body)
        else:
            require(path.read_bytes() == body, f"byte-identical replay {name}")
        return digest(path)

    retain("first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    study = calculate(plan, bound, pin)
    print(json.dumps({"status": "PASS", "study_sha256": retain("study.json", study), "primary": study["primary"]}))


if __name__ == "__main__":
    main()
