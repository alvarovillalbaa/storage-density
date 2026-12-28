"""Freeze and replay sharp upper work bounds for guarded Stanford strings."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-bypass-headroom-v1")
RECEIPT = OWNER / "docs/results/2026/11-26/stanford-bypass-headroom-verification.json"
FILES = ("README.md", "protocol.json", "run_work.py", "work.py", "audit_work.py", "tests/test_work.py")

sys.path.insert(0, str(PARENT))
import run_headroom as headroom
sys.path.pop(0)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def check(condition, message):
    if not condition:
        raise ValueError(message)


def bind(plan):
    check(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned exact headroom receipt")
    receipt = read(RECEIPT)
    check(receipt["status"] == "PASS" and receipt["source"]["dataset_doi"] == plan["dataset_doi"],
          "same verified Stanford archive")
    for file, pin in receipt["files_sha256"].items():
        check(digest(OWNER / file) == pin, f"unchanged headroom artifact {file}")
    for file, pin in read(PARENT / "freeze.json")["files_sha256"].items():
        check(digest(PARENT / file) == pin, f"unchanged headroom method {file}")
    old = read(PARENT / "protocol.json")
    check(all(plan[a] == old[b] for a, b in (("cell_floor_V", "cutoff_V"), ("bias_halfwidths_V", "bias_halfwidths_V"),
              ("bus_floors_V", "bus_floors_V"), ("bypass_drops_V", "drops_V"))), "same registered bypass arms")
    series, chain, guarded = headroom.bind(old)
    return series, chain, guarded, read(PARENT / "results/study.json")


def settings(plan):
    return product(plan["bias_halfwidths_V"], plan["bus_floors_V"], plan["bypass_drops_V"])


def row_id(row):
    return row["model"], row["ambient_C"], row["rate_C"]


def summarize(rows, plan):
    summary = {}
    for width, floor, drop in settings(plan):
        arms = [r["by_bias_V"][width][floor][drop] for r in rows]
        highest = [r["supremum_Wh"] for r in arms]
        old = [r["prior_paired_bounds_Wh"][1] for r in arms]
        reductions = [p - m for p, m in zip(old, highest, strict=True)]
        summary.setdefault(width, {}).setdefault(floor, {})[drop] = {
            "mean_supremum_Wh": sum(highest) / len(arms), "mean_prior_upper_Wh": sum(old) / len(arms),
            "mean_upper_reduction_Wh": sum(reductions) / len(arms), "largest_upper_reduction_Wh": max(reductions),
            "tightened": sum(v > 0 for v in reductions), "positive": sum(v > 0 for v in highest),
            "strictly_above_early_and_late_corners": sum(r["supremum_Wh"] > r["best_corner_Wh"] for r in arms),
            "unattained": sum(not r["attained"] for r in arms)}
    return summary


def analyze(plan, bound, pin):
    from voltage_profile import Profile
    from work import maxima

    series, chain, guarded, prior = bound
    source, original, _ = chain.bind(read(series.PARENT / "protocol.json"))
    profiles, _ = chain.profiles(source, original)
    rows = []
    cutoff = Q(plan["cell_floor_V"])
    for old, parent in zip(guarded["cases"], prior["cases"], strict=True):
        model, ambient, rate = row_id(old)
        check(row_id(parent) == (model, ambient, rate), "same case order")
        cells = {k: profiles[model, k][ambient, rate] for k in range(1, 7)}
        late = {k: cells[k].crossing(cutoff)[1] for k in cells}
        check(None not in late.values() and all(min(c.profile.volts) > 0 for c in cells.values()), "observed positive-voltage cutoffs")
        widths, floors, drops = [list(map(Q, plan[k])) for k in ("bias_halfwidths_V", "bus_floors_V", "bypass_drops_V")]
        result = maxima(cells, Profile, late, widths, floors, drops, cutoff)
        arms = {}
        for width, floor, drop in settings(plan):
            value = result[Q(width)][Q(floor), Q(drop)]
            former = old["by_error_V"][width]["arms"][floor][drop]
            label = parent["by_bias_V"][width]["drops_V"][drop]["floors_V"][floor]["label"]
            bounds = list(map(Q, former["paired_gain_Wh"]))
            corner = max(Q(former[key]) for key in ("early_corner_gain_Wh", "late_corner_gain_Wh"))
            supremum = value["supremum_Wh"]
            check(0 <= bounds[0] <= corner <= supremum <= bounds[1] and (supremum == 0) == (label == "zero_gain"),
                  "sharp bound inside parent enclosure and same gain sign")
            check(Q(width) != 0 or (value["attained"] and supremum == bounds[0] == bounds[1]),
                  "no-error arm reproduces fixed schedule")
            arms.setdefault(width, {}).setdefault(floor, {})[drop] = {
                **value, "prior_paired_bounds_Wh": bounds, "best_corner_Wh": corner, "headroom_label": label}
        rows.append({"model": model, "ambient_C": ambient, "rate_C": rate, "by_bias_V": arms})
    check(len(rows) == 12, "complete twelve-string cohort")
    return {"study": plan["version"], "freeze_sha256": pin, "cases": rows, "summary": summarize(rows, plan)}


def manifest(plan):
    return {"study": plan["version"], "before_first_work_extrema": True,
            "files_sha256": {name: digest(HERE / name) for name in FILES}}


def frozen(plan, pin):
    path = HERE / "freeze.json"
    check(pin == digest(path) and read(path) == manifest(plan), "external pin and unchanged work method")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    bound = bind(plan)

    def save(path, card):
        payload = (json.dumps(card, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()
        if args.action == "replay":
            check(path.read_bytes() == payload, f"exact replay {path.name}")
        else:
            with path.open("xb") as stream:
                stream.write(payload)

    if args.action == "freeze":
        save(HERE / "freeze.json", manifest(plan))
        print(digest(HERE / "freeze.json"))
        return
    pin = args.freeze_sha256
    frozen(plan, pin)
    output = HERE / "results"
    if args.action == "capture":
        output.mkdir()
    save(output / "first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    save(output / "study.json", analyze(plan, bound, pin))
    print(json.dumps({"status": "PASS", "study_sha256": digest(output / "study.json")}))


if __name__ == "__main__":
    main()
