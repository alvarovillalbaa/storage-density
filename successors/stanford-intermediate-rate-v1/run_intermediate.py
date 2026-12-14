"""Measure the additional rate and test interpolation without refitting."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
import gzip
from itertools import pairwise, product
import json
from pathlib import Path
import sys

from rates import contains, cutoff_energy, metric_prediction


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PRIOR = HERE.with_name("stanford-electrothermal-frontier-v1")
RECEIPT = OWNER / "docs/results/2026/11-27/stanford-electrothermal-frontier-verification.json"
METHOD = ("README.md", "protocol.json", "intake_2c.py", "source-manifest.json", "source-readback.json",
          "step5-2c.csv.gz", "rates.py", "run_intermediate.py", "audit_intermediate.py", "tests/test_rates.py")
sys.path.insert(0, str(PRIOR))
import run_frontier as previous
from run_frontier import claim, digest, encode, need, read
from frontier import Limit, caps, compare, prefix
sys.path.pop(0)


def bind(plan):
    need(digest(RECEIPT) == plan["frontier_receipt_sha256"], "pinned paired 1C and 3C evidence")
    receipt = read(RECEIPT)
    need(receipt["status"] == "PASS" and receipt["source"]["dataset"].endswith(plan["dataset_doi"]),
         "same Stanford versioned archive")
    for path, pin in receipt["files_sha256"].items():
        need(digest(OWNER / path) == pin, f"producer pin {path}")
    old_plan = read(PRIOR / "protocol.json")
    previous.check_freeze(old_plan, receipt["freeze_sha256"])
    parent = previous.bind(old_plan)
    original = read(PRIOR / "results/study.json")
    need(plan["durations_s"] == old_plan["duration_s"], "same duration grid")
    return parent, original


def freeze(plan):
    return {"study": plan["study"], "before_first_2C_comparison": True,
            "files_sha256": {f: digest(HERE / f) for f in METHOD}}


def check_freeze(plan, pin):
    p = HERE / "freeze.json"
    need(digest(p) == pin and read(p) == freeze(plan), "external pin and exact method")


def load_2c(plan, source):
    manifest = read(HERE / "source-manifest.json")
    intake = read(HERE / "source-readback.json")
    rate = plan["new_rate_C"]
    ids = {f"{model}_k{cell}_{rate}C_{temp:02d}degC.xlsx": (model, cell, temp, rate)
           for model, cell, temp in product(source["models"], source["cells"], source["ambient_c"])}
    expected = {record["filename"]: record for record in manifest["files"]}
    by_file = {record["workbook"]: record for record in intake["files"]}
    need(manifest["doi"] == plan["dataset_doi"] and manifest["version"] == 2
         and set(expected) == set(by_file) == set(ids) and len(expected) == len(manifest["files"]) == 36
         and len(by_file) == len(intake["files"]) and intake["source_archive_checks"] == 36
         and intake["source_manifest_sha256"] == digest(HERE / "source-manifest.json")
         and intake["export_sha256"] == digest(HERE / "step5-2c.csv.gz"), "complete 2C intake and readback pins")
    for name, record in by_file.items():
        need((record["source_bytes"], record["source_sha256"]) ==
             (expected[name]["size"], expected[name]["sha256"]), f"matching provider hash {name}")
    rows = defaultdict(list)
    with gzip.open(HERE / "step5-2c.csv.gz", "rt", encoding="ascii", newline="") as f:
        tape = csv.reader(f)
        need(next(tape) == ["workbook", "step_s", "voltage_v", "current_a", "surface_c"], "original sample schema")
        for name, time, volts, current, surface in tape:
            t, v, i, s = map(Q, (time, volts, current, surface))
            need(name in ids and t >= 0 and v > Q("0.025") and i < 0, "valid loaded 2C sample")
            rows[name].append((t, v, -i, s))
    need(set(rows) == set(ids) and sum(map(len, rows.values())) == intake["sample_count"], "complete new observations")
    for name, trace in rows.items():
        need(len(trace) == by_file[name]["step5_samples"] and len(trace) > 1, "complete step 5")
        duration = trace[-1][0] - trace[0][0]
        charge = Q(0)
        for a, b in pairwise(trace):
            dt = b[0] - a[0]
            need(0 < dt <= source["maximum_check_gap_s"], f"admissible clock {name}")
            charge += dt*(a[2]+b[2])/2
        target = source["models"][ids[name][0]]["nominal_ah"] * rate
        need(abs(charge/(duration*target)-1) <= source["maximum_mean_current_deviation_fraction"],
             f"loaded current matches the 2C cohort {name}")
    return dict(rows), ids


def restore_region(row):
    if row is None:
        return None
    return tuple(Limit(Q(value), closed) for value, closed in row)


def compare_rates(plan, bound, pin):
    parent, old = bound
    traces, ids, source, arms = previous.inputs(parent)
    fresh, new_ids = load_2c(plan, source)
    voltage = Q(parent["cutoff_V"])
    primary = plan["primary"]
    shot = str(primary["duration_s"])
    rate = plan["new_rate_C"]
    both = (1, 3)
    all_rates = [1, rate, 3]
    added = {}
    for name, trace in fresh.items():
        mass = source["models"][new_ids[name][0]]["listed_mass_kg"]
        added[name] = {}
        for duration in plan["durations_s"]:
            card = {}
            for arm, (shift_v, shift_t) in arms.items():
                extremal = prefix(trace, mass, duration, shift_v, shift_t)
                card[arm] = {"extrema": extremal, "region": caps(extremal, duration, voltage)}
            added[name][str(duration)] = card
    upstream = old["traces"]
    records = {**upstream, **added}
    names = {identity: name for name, identity in (ids | new_ids).items()}
    energies = {name: cutoff_energy(trace, voltage) for name, trace in (traces | fresh).items()}
    cohorts = {}
    predictions = {}
    for temp, model in product(source["ambient_c"], source["models"]):
        by_duration = {}
        for duration, arm in product(plan["durations_s"], arms):
            day = str(duration)
            options = [{r: restore_region(records[names[model, cell, temp, r]][day][arm]["region"])
                        for r in all_rates} for cell in source["cells"]]
            baseline = compare(both, options, parent["power_floors_W_per_kg"], parent["surface_rise_budgets_K"])
            inherited = old["comparisons"][str(temp)][model][day][arm]
            for name in baseline:
                need(encode(baseline[name]) == encode(inherited[name]), "unmodified inherited frontier")
            extended = compare(all_rates, options, parent["power_floors_W_per_kg"], parent["surface_rise_budgets_K"])
            by_duration.setdefault(day,{})[arm] = {
                "extended": extended,
                "one_common_rate_changed": extended["one_rate"]["corners"] != baseline["one_rate"]["corners"],
                "per_specimen_rate_changed": extended["per_specimen"]["corners"] != baseline["per_specimen"]["corners"]}
        cohorts.setdefault(str(temp),{})[model] = by_duration
        for cell in source["cells"]:
            first, center, last = [names[model, cell, temp, r] for r in all_rates]
            rows = {}
            power, rise = primary["power_W_per_kg"], primary["surface_rise_K"]
            for arm in arms:
                extrema = [records[n][shot][arm]["extrema"] for n in (first, center, last)]
                normalized = [None if e is None else [tuple(map(Q, x)) for x in e] for e in extrema]
                x, observed, y = normalized
                forecast = metric_prediction(x,y,observed,voltage,power,rise)
                forecast["measured_test_pass"] = contains(restore_region(added[center][shot][arm]["region"]), power, rise)
                rows[arm] = forecast
            work = [energies[n] for n in (first, center, last)]
            energy_error = None
            if all(x["status"] != "right_censored" for x in work):
                energy_error = work[1]["work_Wh"]-(work[0]["work_Wh"]+work[2]["work_Wh"])/2
            predictions[center] = {"issue_duration_s": int(shot), "by_arm": rows,
                                   "observed_minus_midpoint_work_Wh": energy_error}
    return {"study": plan["study"], "freeze_sha256": pin, "new_rate_C": rate, "rate_labels_C": all_rates,
            "sample_count_2C": sum(map(len, fresh.values())), "trace_count_2C": len(fresh),
            "traces_2C": added, "cohorts": cohorts, "midpoint_checks": predictions, "energy_at_3V": energies}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = read(HERE / "protocol.json")
    bound = bind(plan)
    folder = HERE / "results"
    if args.action == "seal":
        need(not folder.exists(), "unattempted version")
        claim(HERE / "freeze.json", freeze(plan))
        print(digest(HERE / "freeze.json"))
        return
    pin = args.freeze_sha256
    check_freeze(plan, pin)
    first = {"study": plan["study"], "freeze_sha256": pin, "exclusive": True}
    marker, body = folder / "first-attempt.json", folder / "study.json"
    if args.action == "capture":
        folder.mkdir()
        claim(marker, first)
        claim(body, compare_rates(plan, bound, pin))
    else:
        need(marker.read_bytes() == encode(first), "same first attempt")
        need(body.read_bytes() == encode(compare_rates(plan, bound, pin)), "byte-identical replay")
    print(json.dumps({"status": "PASS", "study_sha256": digest(body)}))


if __name__ == "__main__":
    main()
