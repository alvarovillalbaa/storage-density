"""Capture and replay whole-cell transfer at the Stanford discharge cutoffs."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

from transfer import Cell, contrast_bounds, correction, donor_groups, verdict


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-temperature-rate-v1")
RECEIPT = OWNER / "docs/results/2026/11-25/stanford-temperature-rate-verification.json"
FILES = ("README.md", "protocol.json", "run.py", "transfer.py", "audit.py", "tests/test_transfer.py")


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def bind(plan):
    require(digest(RECEIPT) == plan["parent_receipt_sha256"], "pinned temperature-rate receipt")
    receipt = load(RECEIPT)
    require(receipt["status"] == "PASS", "accepted temperature-rate study")
    for name, pin in receipt["sha256"].items():
        require(digest(OWNER / name) == pin, f"unchanged parent evidence {name}")
    freeze = load(PARENT / "freeze.json")
    for name, pin in freeze["files_sha256"].items():
        require(digest(PARENT / name) == pin, f"unchanged parent source {name}")
    spec = importlib.util.spec_from_file_location("stanford_temperature_rate", PARENT / "run.py")
    parent = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(PARENT))
    try:
        spec.loader.exec_module(parent)
    finally:
        sys.path.pop(0)
    return parent, load(PARENT / "protocol.json"), load(PARENT / "results/study.json")


def source_cells(plan, parent_plan, cutoff, rows, curves):
    roles = tuple(tuple(parent_plan["roles"][x]) for x in ("reference", "cold", "high_rate", "combined_target"))
    capacity = {m: Q(v) for m, v in plan["rated_capacity_Ah"].items()}
    radius = Q(parent_plan["cutoff_offset_V"])
    cells = {}
    for archived in rows:
        key = archived["model"], archived["cell"]
        require(key not in cells and key in curves, "unique archived cell identity")
        shape = [curves[key][r] for r in roles]
        energy = []
        for curve, corner in zip(shape, archived["source_corners"], strict=True):
            status, stop = curve.crossing(cutoff)
            require(stop is not None and (status, stop) == (corner["status"], Q(corner["stop_Ah"])),
                    "exact observed nominal crossing")
            energy.append(curve.work(stop))
        require(energy == [Q(corner["energy_Wh"]) for corner in archived["source_corners"]],
                "exact source corner energy")
        ranges = []
        for curve, nominal in zip(shape, energy, strict=True):
            low_status, left = curve.crossing(cutoff + radius)
            high_status, right = curve.crossing(cutoff - radius)
            require(left is not None and right is not None, ("observed offset crossings", low_status, high_status))
            low, high = curve.work(left), curve.work(right)
            require(0 <= low <= nominal <= high, "ordered observed first-crossing energies")
            ranges.append((low, high))
        (r0, r1), (c0, c1), (f0, f1), actual = ranges
        additive_range = c0 + f0 - r1, c1 + f1 - r0
        r, c, fast, target = energy
        raw = c + fast - r
        require(raw == Q(archived["scalar"]["additive_raw_Wh"]), "exact additive origin")
        expected = archived["offset_sensitivity"]["actual_minus_additive_raw_Wh"]
        require((actual[0] - additive_range[1], actual[1] - additive_range[0]) == tuple(map(Q, expected)),
                "exact parent residual interval")
        cells[key] = Cell(*key, capacity[key[0]], raw, target, additive_range, actual)
    require(set(cells) == set(curves), "complete inherited cell roster")
    return list(cells.values())


def forecast_cells(cells):
    require(len(cells) == 18 and Counter(c.model for c in cells) == {"LFP": 6, "NCA": 6, "NMC": 6},
            "six cells of each of three commercial models")
    outputs = []
    for target in cells:
        base = max(Q(0), target.additive)
        estimates = {"additive": {"prediction_Wh": base, "error_Wh": base - target.measured}}
        for name, donors in donor_groups(target, cells).items():
            require(len(donors) == (5 if name == "same_model" else 12) and target not in donors,
                    "complete disjoint donor fold")
            delta, band = correction(target.rated_ah, donors)
            require(band[0] <= delta <= band[1], "nominal correction inside its box")
            bounds = contrast_bounds(target.additive_range, band, target.measured_range)
            adjusted = max(Q(0), target.additive + delta)
            contrast = abs(adjusted - target.measured) - abs(base - target.measured)
            require(bounds[0] <= contrast <= bounds[1], "nominal paired contrast inside its box")
            estimates[name] = {"prediction_Wh": adjusted, "error_Wh": adjusted - target.measured,
                               "donors": [[d.model, d.label] for d in donors], "correction_Wh": delta,
                               "correction_box_Wh": band, "contrast_Wh": contrast,
                               "contrast_box_Wh": bounds, "offset_verdict": verdict(bounds)}
        outputs.append({"cell": target._asdict(), "arms": estimates})
    return outputs


def summarize(rows):
    output = {}
    for arm in ("additive", "same_model", "other_models"):
        samples = [row["arms"][arm] for row in rows]
        errors = [sample["error_Wh"] for sample in samples]
        result = {"MAE_Wh": sum(map(abs, errors)) / len(errors),
                  "bias_Wh": sum(errors) / len(errors), "max_absolute_Wh": max(map(abs, errors))}
        if arm != "additive":
            differences = [sample["contrast_Wh"] for sample in samples]
            result.update({"nominal_better": sum(x < 0 for x in differences),
                           "nominal_worse": sum(x > 0 for x in differences), "nominal_tied": differences.count(0),
                           "offset_verdicts": dict(Counter(row["offset_verdict"] for row in samples))})
        output[arm] = result
    return output


def calculate(plan, parent, parent_plan, previous, freeze_hash):
    prior, original, _ = parent.bind(parent_plan)
    curves, difference = parent.profiles(prior, original)
    require(difference == Q(previous["max_source_reconstruction_difference_Wh"]), "same reconstructed source")
    results = {}
    for cutoff in parent_plan["cutoffs_V"]:
        inherited = previous["cutoffs_V"][cutoff]
        cells = source_cells(plan, parent_plan, Q(cutoff), inherited["rows"], curves)
        rows = forecast_cells(cells)
        groups = {model: [row for row in rows if row["cell"]["model"] == model]
                  for model in plan["rated_capacity_Ah"]}
        summary = {name: summarize(group) for name, group in {"all": rows, **groups}.items()}
        for name, arms in summary.items():
            prior_scores = inherited["summary"][name]["MAE_Wh_per_arm"]
            require(arms["additive"]["MAE_Wh"] == Q(prior_scores["additive"]), "exact parent additive MAE")
        results[cutoff] = {"rows": rows, "summary": summary, "parent_MAE_Wh": {
            name: inherited["summary"][name]["MAE_Wh_per_arm"] for name in summary}}
    primary = results[parent_plan["primary_cutoff_V"]]["summary"]
    passed = all(arms["same_model"]["MAE_Wh"] < arms["additive"]["MAE_Wh"] for arms in primary.values())
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": freeze_hash,
            "primary_comparison_met": passed, "source_counts": previous["source_counts"], "cutoffs_V": results}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("freeze", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    args = cli.parse_args()
    plan = load(HERE / "protocol.json")
    ancestors = bind(plan)
    freeze = HERE / "freeze.json"
    payload = {"version": plan["version"], "before_first_transfer_fit_and_score": True,
               "files_sha256": {name: digest(HERE / name) for name in FILES}}
    if args.action == "freeze":
        with freeze.open("xb") as writer:
            writer.write(encoded(payload))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(pin == digest(freeze) and load(freeze) == payload, "external pin and unchanged transfer study")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()

    def retain(name, value):
        path, body = out / name, encoded(value)
        if args.action == "capture":
            with path.open("xb") as writer:
                writer.write(body)
        else:
            require(path.read_bytes() == body, f"exact replay of {name}")

    retain("first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    result = calculate(plan, *ancestors, pin)
    retain("study.json", result)
    print(json.dumps({"status": result["status"], "criterion_met": result["primary_comparison_met"],
                      "study_sha256": digest(out / "study.json")}))


if __name__ == "__main__":
    main()
