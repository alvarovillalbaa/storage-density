"""Compare cutoff energy in the accepted Stanford and new Chen records."""

import argparse
from hashlib import sha256
import json
from math import fsum
import runpy
from statistics import mean, median

from chen import HERE, decode, require


FROZEN = ("README.md", "protocol.json", "source-manifest.json", "chen.py", "run.py",
          *(f"source/LGM50_cell{n}.csv" for n in ("02", "03", "04")))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def stanford(plan):
    folder = HERE.parent / "stanford-discharge-energy-v1"
    freeze = load(folder / "freeze.json")
    require(digest(folder / "freeze.json") == plan["stanford_freeze_sha256"], "accepted Stanford freeze")
    for name in ("study.py", "audit.py", "protocol.json", "step5.csv.gz"):
        require(digest(folder / name) == freeze["files_sha256"][name], f"unchanged Stanford input {name}")
    result_path = HERE.parents[1] / "docs/results/2026/11-25/stanford-discharge-energy-first.json"
    require(digest(result_path) == plan["stanford_first_result_sha256"], "accepted Stanford first result")
    earlier = load(result_path)
    require(earlier["source_doi"] == plan["stanford_doi"], "Stanford DOI")
    return runpy.run_path(str(folder / "study.py")), runpy.run_path(str(folder / "audit.py")), earlier


def estimate(trace, cutoffs, lab, audit):
    outputs, gap, current = lab["crossings"](trace, cutoffs)
    estimates = {}
    for cutoff, (status, elapsed, energy, low, high) in outputs.items():
        ref = audit["numeric_reference"](trace, cutoff)
        require(status == ref[0] and abs(elapsed - ref[1]) <= 1e-9, "independent crossing time")
        for actual, expected in zip((energy, low, high), ref[2:], strict=True):
            require(actual is None if expected is None else abs(actual - expected) <= 1e-10,
                    "independent Simpson energy and stop interval")
        estimates[str(cutoff)] = {
            "status": status, "seconds_from_first": elapsed,
            "energy_wh": energy, "lower_wh": low, "upper_wh": high,
        }
    return estimates, gap, current


def ratio(rows, cutoff):
    ref = rows["2.7"]
    row = rows[str(cutoff)]
    if ref["upper_wh"] is None or row["upper_wh"] is None or ref["lower_wh"] <= 0:
        return None
    return {
        "point": row["energy_wh"] / ref["energy_wh"],
        "lower": row["lower_wh"] / ref["upper_wh"],
        "upper": min(1.0, row["upper_wh"] / ref["lower_wh"]),
    }


def bracket_relation(lower, upper, envelope):
    if upper < envelope[0] or lower > envelope[1]:
        return "disjoint"
    if lower >= envelope[0] and upper <= envelope[1]:
        return "contained"
    return "partial_overlap"


def transfer(st_reference, cases, cutoff):
    key = str(cutoff)
    ratios = [ratio(r["stops"], cutoff) for r in st_reference]
    energies = [r["stops"][key] for r in st_reference]
    require(all(r is not None for r in ratios), "six fully observed Stanford reference ratios")
    retention = [min(r["lower"] for r in ratios), max(r["upper"] for r in ratios)]
    absolute = [min(r["lower_wh"] for r in energies), max(r["upper_wh"] for r in energies)]
    median_ratio = median(x["point"] for x in ratios)
    median_energy = median(x["energy_wh"] for x in energies)
    scores = []
    for case in cases:
        new = ratio(case["stops"], cutoff)
        row = case["stops"][key]
        if new is None:
            scores.append({"cell": case["cell"], "status": "censored_or_unresolved"})
            continue
        prediction = median_ratio * case["stops"]["2.7"]["energy_wh"]
        scores.append({
            "cell": case["cell"], "retention": new,
            "retention_relation": bracket_relation(new["lower"], new["upper"], retention),
            "energy_relation": bracket_relation(row["lower_wh"], row["upper_wh"], absolute),
            "observed_wh": row["energy_wh"], "scaled_prediction_wh": prediction,
            "absolute_prediction_error_wh": abs(median_energy - row["energy_wh"]),
            "scaled_prediction_error_wh": abs(prediction - row["energy_wh"]),
        })
    valid = [x for x in scores if "observed_wh" in x]
    return {
        "cutoff_v": cutoff, "stanford_energy_outer_envelope_wh": absolute,
        "stanford_retention_outer_envelope": retention, "stanford_median_wh": median_energy,
        "stanford_median_retention": median_ratio, "chen_matches": scores,
        "absolute_predictor_mae_wh": mean(x["absolute_prediction_error_wh"] for x in valid) if valid else None,
        "scaled_predictor_mae_wh": mean(x["scaled_prediction_error_wh"] for x in valid) if valid else None,
    }


def calculate(plan, pin):
    lab, audit, prior = stanford(plan)
    matched = plan["matched"]
    cutoffs = plan["cutoffs_v"]
    current_low, current_high = matched["mean_current_a"]
    reference_rows = {}
    for row in prior["rows"]:
        if all(row[key] == matched[key] for key in ("model", "ambient_c", "label_rate_c")):
            reference_rows.setdefault(row["workbook"], []).append(row)
    require(len(reference_rows) == 6 and all(len(v) == len(cutoffs) for v in reference_rows.values()),
            "complete matched Stanford roster")
    traces = lab["read_traces"]()
    st = []
    secant_controls = []
    for name, prior_rows in sorted(reference_rows.items()):
        trace = traces[name]
        stops, gap, current = estimate(trace, cutoffs, lab, audit)
        require(current_low <= current <= current_high, "matched Stanford current")
        for row in prior_rows:
            value = stops[str(row["cutoff_v"])]
            require(row["valid_for_ranking"] and row["status"] == value["status"]
                    and row["energy_wh"] == value["energy_wh"]
                    and row["energy_lower_wh"] == value["lower_wh"]
                    and row["energy_upper_wh"] == value["upper_wh"], "identical accepted Stanford comparison")
        coarse = trace[::plan["stanford_decimation_stride"]]
        if coarse[-1] != trace[-1]:
            coarse = coarse + [trace[-1]]
        reduced, gap_reduced, _ = estimate(coarse, cutoffs, lab, audit)
        st.append({"workbook": name, "samples": len(trace), "gap_s": gap, "mean_current_a": current, "stops": stops})
        secant_controls.append({
            "workbook": name, "coarse_gap_s": gap_reduced, "coarse_samples": len(coarse), "stops": reduced,
            "largest_point_energy_change_wh": max(abs(stops[k]["energy_wh"] - reduced[k]["energy_wh"]) for k in stops),
            "retention_3_2_change": ratio(reduced, 3.2)["point"] - ratio(stops, 3.2)["point"],
        })
    source = load(HERE / "source-manifest.json")
    require(source["doi"] == plan["chen_doi"] and source["license"] == "CC BY 4.0", "Chen source identity and rights")
    chen = []
    for entry in source["files"]:
        for run in decode(entry, plan):
            stops, gap, current = estimate(run.trace, cutoffs, lab, audit)
            require(gap <= plan["chen_maximum_step_gap_s"]
                    and abs(current - run.expected_current) <= plan["chen_mean_current_tolerance_a"],
                    "published discharge current and maximum logged time gap")
            end_energy = audit["numeric_reference"](run.trace, 0.0)[2]
            chamber_mean = fsum(
                (b[0] - a[0]) * (ca + cb) / 2
                for a, b, ca, cb in zip(run.trace, run.trace[1:], run.chamber_c, run.chamber_c[1:])
            ) / (run.trace[-1][0] - run.trace[0][0])
            chen.append({
                "cell": run.cell, "step": run.step, "label_rate_c": run.rate, "mean_current_a": current,
                "time_weighted_chamber_c": chamber_mean, "samples": len(run.trace),
                "max_gap_s": gap, "stops": stops, "retention_3_2": ratio(stops, 3.2),
                "full_logged_step_energy_wh": end_energy,
                "logged_counter_change_wh": run.logged_energy_change_wh,
                "signed_energy_counter_difference_wh": end_energy - run.logged_energy_change_wh,
            })
    expected = {(cell, data["label_rate_c"]) for cell in plan["chen_cells"]
                for data in plan["chen_discharge_steps"].values()}
    require(len(chen) == len(expected) and {(x["cell"], x["label_rate_c"]) for x in chen} == expected,
            "three Chen cells and all four full discharges")
    targets = [x for x in chen if x["label_rate_c"] == matched["label_rate_c"]]
    require(len(targets) == 3 and all(current_low <= x["mean_current_a"] <= current_high for x in targets),
            "same 5 A match in Chen and Stanford")
    return {
        "version": plan["version"], "freeze_sha256": pin,
        "source_dois": [plan["stanford_doi"], plan["chen_doi"]],
        "counts": {"stanford": len(st), "stanford_decimation": len(secant_controls),
                   "chen": len(chen), "chen_matching": len(targets)},
        "stanford": st, "stanford_decimation": secant_controls, "chen": chen,
        "matched_transfer": [transfer(st, targets, cutoff) for cutoff in cutoffs if cutoff != 2.7],
    }


def freeze_payload(plan):
    return {"version": plan["version"], "before_first_matched_cutoff_calculation": True,
            "files_sha256": {name: digest(HERE / name) for name in FROZEN}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan = load(HERE / "protocol.json")
    freeze = HERE / "freeze.json"
    if args.action == "freeze":
        with freeze.open("xb") as stream:
            stream.write(encoded(freeze_payload(plan)))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == freeze_payload(plan), "external pin and frozen files")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()
        with (out / "first-attempt.json").open("xb") as stream:
            stream.write(encoded({"freeze_sha256": pin, "exclusive": True}))
    result = encoded(calculate(plan, pin))
    dest = out / "study.json"
    if args.action == "capture":
        with dest.open("xb") as stream:
            stream.write(result)
    else:
        require(result == dest.read_bytes(), "exact matched-study replay")
    print(json.dumps({"status": "PASS", "freeze_sha256": pin, "study_sha256": digest(dest)}))


if __name__ == "__main__":
    main()
