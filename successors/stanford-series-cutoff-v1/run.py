"""Freeze, capture, and replay the exact Stanford series composition."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

from series import compare


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / "stanford-temperature-rate-v1"
RECEIPT = OWNER / "docs/results/2026/11-25/stanford-temperature-rate-verification.json"
RAW = HERE.parent / "stanford-discharge-energy-v1" / "step5.csv.gz"
FROZEN = ("README.md", "protocol.json", "series.py", "run.py", "audit.py", "tests/test_series.py")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def bind(plan):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned parent verification")
    require(digest(RAW) == plan["projection_sha256"], "pinned raw projection")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS" and receipt["source"]["doi"] == plan["dataset_doi"],
            "accepted source and version")
    for name, pin in receipt["sha256"].items():
        require(digest(OWNER / name) == pin, f"unchanged parent evidence {name}")
    for name, pin in load(PARENT / "freeze.json")["files_sha256"].items():
        require(digest(PARENT / name) == pin, f"unchanged parent method {name}")
    spec = importlib.util.spec_from_file_location("temperature_rate_run", PARENT / "run.py")
    parent = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PARENT))
    try:
        spec.loader.exec_module(parent)
    finally:
        sys.path.pop(0)
    return parent


def study(plan, pin, parent):
    from voltage_profile import Profile, knots

    parent_plan = load(PARENT / "protocol.json")
    prior, original, _ = parent.bind(parent_plan)
    profiles, discrepancy = parent.profiles(prior, original)
    rows = []
    for model in plan["models"]:
        for ambient, rate in plan["conditions"]:
            cells = {name: profiles[model, name][ambient, rate]
                     for label, name in sorted(profiles) if label == model}
            require(len(cells) == plan["cells_per_string"], "complete series cohort")
            shapes = tuple(c.profile for c in cells.values())
            require(all(p.charge[0] == 0 and min(p.volts) > 0 for p in shapes),
                    "positive-voltage traces sharing charge origin")
            shared = min(p.charge[-1] for p in shapes)
            domain = knots(shapes, shared)
            summed = Profile(domain, tuple(sum(p.at(q) for p in shapes) for q in domain))
            for cutoff in plan["cutoffs_V"]:
                rows.append({"model": model, "ambient_C": ambient, "label_rate_C": rate,
                             **compare(cells, summed, Q(cutoff))})
    primary = [r for r in rows if r["cutoff_V"] == Q(plan["primary_cutoff_V"])]
    return {
        "study": plan["version"], "freeze_sha256": pin,
        "parent_max_interpolation_difference_Wh": discrepancy,
        "cases": rows,
        "primary": {
            "cutoff_V": Q(plan["primary_cutoff_V"]),
            "strings": len(primary),
            "positive_delay_with_below_threshold": sum(r["positive_delay_with_below_threshold"] for r in primary),
            "initial_first_cell_trips": sum(r["first_cell"]["state"] == "initial_at_or_below" for r in primary),
            "total_voltage_censored": sum(r["total_voltage"]["state"] == "right_censored" for r in primary),
        },
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("freeze", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    args = cli.parse_args()
    plan = load(HERE / "protocol.json")
    parent = bind(plan)
    freeze = HERE / "freeze.json"
    baseline = {"study": plan["version"], "frozen_before_series_scores": True,
                "files_sha256": {name: digest(HERE / name) for name in FROZEN}}
    if args.action == "freeze":
        with freeze.open("xb") as writer:
            writer.write(encoded(baseline))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == baseline, "external pin and unchanged protocol")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()

    def keep(name, record):
        path = out / name
        value = encoded(record)
        if args.action == "capture":
            with path.open("xb") as writer:
                writer.write(value)
        else:
            require(path.read_bytes() == value, f"byte-identical replay {name}")

    keep("first-attempt.json", {"freeze_sha256": pin, "exclusive": True})
    result = study(plan, pin, parent)
    keep("study.json", result)
    print(json.dumps({"status": "PASS", **result["primary"], "study_sha256": digest(out / "study.json")}, default=str))


if __name__ == "__main__":
    main()
