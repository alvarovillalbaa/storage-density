"""Compare measured sodium-ion terminal work under shared voltage cutoffs."""

import argparse
import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha1, sha256
from itertools import pairwise, product
import json
from pathlib import Path
import sys

from source import HEADER

HERE = Path(__file__).resolve().parent
METHOD = HERE.with_name("stanford-matched-charge-v1")
sys.path.insert(0, str(METHOD))
from charge import SCALE, decompose, reconstruct, require

FILES = ("README.md", "protocol.json", "source.json", "source.py", "study.py", "audit.py")
DATA = HERE / "discharges.csv.gz"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(record):
    return (json.dumps(record, sort_keys=True, separators=(",", ":"), default=str) + "\n").encode()


def claim(path, record):
    with path.open("xb") as output:
        output.write(encoded(record))


def bind():
    plan, manifest = (load(HERE / name) for name in ("protocol.json", "source.json"))
    rows = manifest["rows"]
    keys = {(x["cell"], x["label_rate_C"]) for x in rows}
    require(len(rows) == len(keys) == 4 and keys == set(product(plan["cell_ids"], plan["label_rates_C"])),
            "complete and unique published cell-rate pairings")
    require(len({r["name"] for r in rows}) == len(rows) and len({r["pin"] for r in rows}) == len(rows),
            "each role has a distinct pinned source")
    require(digest(DATA) == plan["source_extract_sha256"] and sha1(gzip.decompress(DATA.read_bytes())).hexdigest()
            == plan["source_csv_sha1"] and digest(METHOD / "charge.py") == plan["charge_method_sha256"],
            "pinned measured extract and inherited electrical accounting")
    levels = tuple(map(Q, plan["cutoffs_V"]))
    require(all(a > b > 0 for a, b in pairwise(levels)) and plan["reference_cutoff_V"] in plan["cutoffs_V"]
            and plan["primary_cutoff_V"] in plan["cutoffs_V"], "unique descending cutoffs and references")
    freeze = {"study": plan["study"], "source_extract_sha256": plan["source_extract_sha256"],
              "charge_method_sha256": plan["charge_method_sha256"], "files_sha256": {n: digest(HERE / n) for n in FILES}}
    return plan, rows, freeze


def points(plan, rows):
    data = {x["name"]: [] for x in rows}
    with gzip.open(DATA, "rt", encoding="ascii", newline="") as stream:
        fields = csv.reader(stream, strict=True)
        require(tuple(next(fields)) == HEADER, "pinned discharge sample columns")
        for name, time, voltage, current in fields:
            data[name].append(tuple(map(int, (time, voltage, current))))
    for row in rows:
        trace = data[row["name"]]
        require(len(trace) == row["samples"] and all(0 < b[0] - a[0] <= plan["maximum_sample_gap_ms"]
                for a, b in pairwise(trace)) and all(v > 0 and i > 0 for _, v, i in trace),
                "expected record count and physically ordered discharge samples")
    return data


def observations(plan, row, trace):
    radius = Q(plan["threshold_sensitivity_V"]) * SCALE
    contact = {}
    for level in plan["cutoffs_V"]:
        threshold = Q(level) * SCALE
        nominal = trace.stop(threshold)
        bracket = trace.stop_bounds(threshold, radius)
        contact[level] = {"status": "RIGHT_CENSORED" if nominal is None else "OBSERVED",
                          "charge_Ah": None if nominal is None else nominal[0],
                          "work_Wh": None if nominal is None else nominal[1],
                          "sensitivity": None if bracket is None else {"charge_Ah": bracket[0], "work_Wh": bracket[1]}}
    reference = plan["reference_cutoff_V"]
    normalizer = contact[reference]
    for level, value in contact.items():
        work, norm = value["work_Wh"], normalizer["work_Wh"]
        value["fraction_of_reference_work"] = None if work is None or not norm else work / norm
        value["listed_mass_specific_work_Wh_kg"] = None if work is None else work / Q(plan["listed_cell_mass_kg"])
        a, b = value["sensitivity"], normalizer["sensitivity"]
        value["fraction_sensitivity"] = None
        if a and b and b["work_Wh"][0] > 0:
            a0, a1 = a["work_Wh"]
            b0, b1 = b["work_Wh"]
            value["fraction_sensitivity"] = (1, 1) if level == reference else (a0/b1, a1/b0)
    duration = Q(trace.points[-1][0] - trace.points[0][0], SCALE)
    q_end, e_end = trace.prefix_at(len(trace.points)-1)
    return {"source": row["name"], "cell": row["cell"], "label_rate_C": row["label_rate_C"],
            "samples": len(trace.points), "duration_s": duration, "mean_discharge_A": 3600*q_end/duration,
            "observed_phase_end_charge_Ah": q_end, "observed_phase_end_work_Wh": e_end, "contacts": contact}


def pairing(plan, trades, outputs):
    cases = []
    for cell, cutoff in product(plan["cell_ids"], plan["cutoffs_V"]):
        ref, high = (trades[cell, rate] for rate in plan["label_rates_C"])
        left, right = (outputs[cell, rate]["contacts"][cutoff] for rate in plan["label_rates_C"])
        bits = plan["charge_inversion_bits"]
        nominal = None
        if left["work_Wh"] is not None and right["work_Wh"] is not None:
            qa, qb = left["charge_Ah"], right["charge_Ah"]
            ea, eb = left["work_Wh"], right["work_Wh"]
            nominal = decompose(ref, high, (qa, qa), (qb, qb), (ea, ea), (eb, eb), bits)
        bound = None
        a, b = left["sensitivity"], right["sensitivity"]
        if a is not None and b is not None:
            bound = decompose(ref, high, a["charge_Ah"], b["charge_Ah"], a["work_Wh"], b["work_Wh"], bits)
        cases.append({"cell": cell, "cutoff_V": cutoff, "nominal": nominal, "sensitivity": bound})
    return cases


def compute(plan, rows, marker):
    data = points(plan, rows)
    traces, outputs = {}, {}
    for row in rows:
        key = row["cell"], row["label_rate_C"]
        trace = reconstruct([(t * (SCALE//1000), v * (SCALE//10000), i * (SCALE//10000))
                             for t, v, i in data[row["name"]]])
        traces[key] = trace
        outputs[key] = observations(plan, row, trace)
    return marker | {"observations": list(outputs.values()), "pairs": pairing(plan, traces, outputs)}


def admit(freeze, pin):
    require(pin == digest(FREEZE) and load(FREEZE) == freeze, "externally pinned study inputs and method")
    return {"study": freeze["study"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    result = OUT / "study.json"
    require(digest(result) == pin and load(OUT / "first-attempt.json") == marker, "pinned captured result")
    return load(result)


def arguments(study=True):
    parser = argparse.ArgumentParser(description=__doc__)
    if study:
        parser.add_argument("action", choices=("seal", "capture", "replay"))
    parser.add_argument("--freeze-sha256")
    parser.add_argument("--study-sha256")
    return parser.parse_args()


def main():
    args = arguments()
    plan, rows, freeze = bind()
    if args.action == "seal":
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    marker = admit(freeze, args.freeze_sha256)
    if args.action == "capture":
        OUT.mkdir()
        claim(OUT / "first-attempt.json", marker)
        claim(OUT / "study.json", compute(plan, rows, marker))
    else:
        require(encoded(recorded(marker, args.study_sha256)) == encoded(compute(plan, rows, marker)),
                "byte-identical voltage-window replay")
    print(digest(OUT / "study.json"))


if __name__ == "__main__":
    main()
