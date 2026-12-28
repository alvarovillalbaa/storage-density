"""Reconstruct the frozen voltage-cutoff comparison from published step-5 samples."""

import argparse
from collections import defaultdict
import csv
import gzip
import hashlib
import io
from itertools import combinations, product
import json
import math
from pathlib import Path
from statistics import median
import xml.etree.ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
PROTOCOL = json.loads((ROOT / "protocol.json").read_text())
TRACE_FIELDS = ("workbook", "step_s", "voltage_v", "current_a", "surface_c")
TRACE_NAME = "step5.csv.gz"
FROZEN = ("README.md", "protocol.json", "source-manifest.json", "study.py", "audit.py", TRACE_NAME)
SPEC_NAME = "manufactuer_specifications.xlsx"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(payload):
    return json.dumps(payload, allow_nan=False, indent=2, sort_keys=True) + "\n"


def expected_experiments():
    return {
        f"{model}_k{cell}_{rate}C_{temp:02d}degC.xlsx": (model, cell, temp, rate)
        for model, cell, temp, rate in product(
            PROTOCOL["models"], PROTOCOL["cells"], PROTOCOL["ambient_c"], PROTOCOL["label_rates_c"]
        )
    }


def worksheet(path):
    with ZipFile(path) as book:
        strings = [
            "".join(node.text or "" for node in item.iter(NS + "t"))
            for item in ET.fromstring(book.read("xl/sharedStrings.xml"))
        ]
        with book.open("xl/worksheets/sheet1.xml") as stream:
            for _, row in ET.iterparse(stream, events=["end"]):
                if row.tag != NS + "row":
                    continue
                values = {}
                for cell in row:
                    address = cell.attrib["r"].rstrip("0123456789")
                    value = cell.findtext(NS + "v")
                    if value is not None:
                        values[address] = strings[int(value)] if cell.get("t") == "s" else value
                yield values
                row.clear()


def check_specification(path):
    rows = worksheet(path)
    header = next(rows)
    if tuple(header[column] for column in "ABEF") != (
        "ESS_Model_Name", "Name", "Nominal_Capacity_Ah", "Cell_Weight_kg"
    ):
        raise ValueError("Unexpected specification columns")
    published = {row["B"]: row for row in rows if "B" in row}
    for model, spec in PROTOCOL["models"].items():
        row = published[model]
        if row["A"] != spec["model"] or not all(
            math.isclose(float(row[column]), spec[field], rel_tol=1e-14)
            for column, field in (("E", "nominal_ah"), ("F", "listed_mass_kg"))
        ):
            raise ValueError(f"Specification mismatch for {model}")


def extract(source, output):
    manifest = json.loads((ROOT / "source-manifest.json").read_text())
    paths = {record["filename"]: record for record in manifest["files"]}
    selected = expected_experiments()
    if set(paths) != {*selected, SPEC_NAME} or len(paths) != len(manifest["files"]):
        raise ValueError("Source manifest omits or duplicates a selected workbook")
    for name, record in paths.items():
        path = source / name
        if path.stat().st_size != record["size"] or digest(path) != record["sha256"]:
            raise ValueError(f"Published bytes differ for {name}")
    check_specification(source / SPEC_NAME)
    with output.open("xb") as file, gzip.GzipFile(
        fileobj=file, filename="", mode="wb", mtime=0
    ) as compressed, io.TextIOWrapper(compressed, encoding="ascii", newline="") as buffer:
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(TRACE_FIELDS)
        for name in sorted(selected):
            rows = worksheet(source / name)
            header = next(rows)
            if tuple(header[column] for column in "CDEFG") != (
                "Step_Time(s)", "Step_Index", "Voltage(V)", "Current(A)", "Surface_Temp(degC)"
            ):
                raise ValueError(f"Unexpected trace columns in {name}")
            entered_discharge = ended_discharge = False
            for row in rows:
                if float(row["D"]) != 5:
                    ended_discharge = entered_discharge
                    continue
                if ended_discharge:
                    raise ValueError(f"Discontinuous step 5 in {name}")
                entered_discharge = True
                writer.writerow((name, *(row[column] for column in "CEFG")))
            if not entered_discharge:
                raise ValueError(f"Missing step 5 in {name}")


def freeze_payload():
    return {
        "before_first_calculation": True,
        "files_sha256": {name: digest(ROOT / name) for name in FROZEN},
    }


def read_traces():
    selected = expected_experiments()
    traces = defaultdict(list)
    with gzip.open(ROOT / TRACE_NAME, "rt", encoding="ascii", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames) != TRACE_FIELDS:
            raise ValueError("Unexpected trace extract columns")
        for row in reader:
            workbook = row["workbook"]
            t, v, i, surface_c = (float(row[field]) for field in TRACE_FIELDS[1:])
            if workbook not in selected or not all(map(math.isfinite, (t, v, i, surface_c))):
                raise ValueError(f"Unexpected sample for {workbook}")
            if t < 0 or v <= 0 or i >= 0:
                raise ValueError(f"Wrong time, voltage or discharge current sign in {workbook}")
            traces[workbook].append((t, v, -i))
    if set(traces) != set(selected):
        raise ValueError("Missing selected traces")
    return traces


def interval_wh(h, v0, i0, v1, i1):
    return h * (2 * v0 * i0 + v0 * i1 + v1 * i0 + 2 * v1 * i1) / 21600


def crossings(trace, cutoffs):
    first_t, first_v, _ = trace[0]
    table = {
        c: (("at_start", 0.0, 0.0, 0.0, 0.0) if first_v <= c else None)
        for c in cutoffs
    }
    energy = charge_as = max_gap = 0.0
    for (t0, v0, i0), (t1, v1, i1) in zip(trace, trace[1:]):
        h = t1 - t0
        if h <= 0:
            raise ValueError("Non-increasing step time")
        max_gap = max(max_gap, h)
        next_energy = energy + interval_wh(h, v0, i0, v1, i1)
        charge_as += h * (i0 + i1) / 2
        for c in cutoffs:
            if table[c] is None and v1 <= c:
                part = (v0 - c) / (v0 - v1)
                at_crossing = energy + interval_wh(h * part, v0, i0, c, i0 + part * (i1 - i0))
                table[c] = ("bracketed", t0 - first_t + part * h, at_crossing, energy, next_energy)
        energy = next_energy
    duration = trace[-1][0] - first_t
    if duration <= 0:
        raise ValueError("Insufficient discharge samples")
    return {
        c: item if item is not None else ("right_censored", duration, energy, energy, None)
        for c, item in table.items()
    }, max_gap, charge_as / duration


def study_rows(traces):
    rows = []
    for name, (model, cell, temp, rate) in sorted(expected_experiments().items()):
        spec = PROTOCOL["models"][model]
        mean_current_expected = rate * spec["nominal_ah"]
        estimates, gap, current = crossings(traces[name], PROTOCOL["cutoffs_v"])
        current_ok = abs(current / mean_current_expected - 1) <= PROTOCOL[
            "maximum_mean_current_deviation_fraction"
        ]
        for cutoff, (status, time, energy, lower, upper) in estimates.items():
            rows.append({
                "workbook": name, "model": model, "cell": cell, "ambient_c": temp,
                "label_rate_c": rate, "cutoff_v": cutoff, "status": status,
                "samples": len(traces[name]), "max_gap_s": gap, "mean_discharge_current_a": current,
                "stop_or_last_s_from_first_sample": time, "energy_wh": energy,
                "energy_lower_wh": lower, "energy_upper_wh": upper,
                "energy_wh_per_nominal_ah": energy / spec["nominal_ah"],
                "energy_wh_per_listed_kg": energy / spec["listed_mass_kg"],
                "valid_for_ranking": current_ok and gap <= PROTOCOL["maximum_check_gap_s"]
                and upper is not None,
            })
    return rows


def comparisons(rows):
    groups = defaultdict(lambda: defaultdict(list))
    for row in rows:
        key = (row["ambient_c"], row["label_rate_c"], row["cutoff_v"])
        groups[key][row["model"]].append(row)
    output = []
    for (temp, rate, cutoff), models in sorted(groups.items()):
        estimates = {}
        for model, records in sorted(models.items()):
            valid = [record for record in records if record["valid_for_ranking"]]
            if len(valid) != len(PROTOCOL["cells"]):
                continue
            mass = PROTOCOL["models"][model]["listed_mass_kg"]
            energies = [record["energy_wh_per_listed_kg"] for record in valid]
            estimates[model] = {
                "min_wh_per_kg": min(energies),
                "median_wh_per_kg": median(energies),
                "max_wh_per_kg": max(energies),
                "bracket_min_wh_per_kg": min(record["energy_lower_wh"] for record in valid) / mass,
                "bracket_max_wh_per_kg": max(record["energy_upper_wh"] for record in valid) / mass,
                "mean_current_range_a": [
                    min(record["mean_discharge_current_a"] for record in valid),
                    max(record["mean_discharge_current_a"] for record in valid),
                ],
            }
        order = sorted(estimates, key=lambda model: estimates[model]["median_wh_per_kg"], reverse=True)
        complete = set(estimates) == set(PROTOCOL["models"])
        robust_pairs = [
            [ahead, behind] for ahead, behind in combinations(order, 2)
            if estimates[ahead]["bracket_min_wh_per_kg"] > estimates[behind]["bracket_max_wh_per_kg"]
        ] if complete else []
        output.append({
            "ambient_c": temp, "label_rate_c": rate, "cutoff_v": cutoff, "models": estimates,
            "median_order": order if complete else None, "robust_pairs": robust_pairs,
        })
    return output


def replay():
    with (ROOT / "freeze.json").open() as stream:
        if json.load(stream) != freeze_payload():
            raise ValueError("Frozen files changed")
    traces = read_traces()
    rows = study_rows(traces)
    return {
        "study": PROTOCOL["study"], "source_doi": PROTOCOL["source_doi"],
        "workbooks": len(traces), "samples": sum(map(len, traces.values())),
        "comparisons": comparisons(rows), "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    extraction = commands.add_parser("extract")
    extraction.add_argument("workbooks", type=Path)
    extraction.add_argument("output", type=Path)
    commands.add_parser("freeze")
    commands.add_parser("replay")
    args = parser.parse_args()
    if args.command == "extract":
        extract(args.workbooks, args.output)
    elif args.command == "freeze":
        with (ROOT / "freeze.json").open("x") as stream:
            stream.write(dump(freeze_payload()))
    else:
        print(dump(replay()), end="")


if __name__ == "__main__":
    main()
