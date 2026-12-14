"""Capture and replay cold-throughput transfer in the Warwick rate groups."""

import argparse
import csv
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import md5, sha256
from itertools import pairwise, product
from pathlib import Path
import io
import json
from zipfile import ZipFile

from discharge import endpoints, error_range, forecast


HERE = Path(__file__).resolve().parent
FILES = ("README.md", "protocol.json", "source-manifest.json", "discharge.py", "run.py", "audit.py", "tests/test_discharge.py")
DONORS = tuple(range(789, 793))
TARGETS = tuple(range(793, 797))


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def load(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def bind(archive, source):
    raw = archive.read_bytes()
    require(len(raw) == source["archive_bytes"] and sha256(raw).hexdigest() == source["archive_sha256"]
            and md5(raw).hexdigest() == source["publisher_md5"], "publisher archive bytes and both digests")


def sampled_steps(raw, current):
    stream = io.StringIO(raw.decode("latin1"), newline="")
    for _ in range(15):
        next(stream)
    reader = csv.DictReader(stream, strict=True)
    fields = ("Step", "Status", "Step Time", "Prog Time", "Cycle", "Voltage", "Current")
    require(all(reader.fieldnames.count(k) == 1 for k in fields), "unambiguous cycler schema")
    next(reader)
    cycles = defaultdict(list)
    previous_program_time = {}
    tied = voltage_changes = 0
    for row in reader:
        if row["Status"] != "DCH":
            continue
        require(row["Step"] == "11" and row["Cycle"] in {"1", "2"}, "only registered galvanostatic steps")
        t, clock, v, i = (Q(row[name]) for name in ("Step Time", "Prog Time", "Voltage", "Current"))
        require(v > 0 and abs(-i - current) <= current / 10, "positive voltage and supported discharge current")
        cycle = int(row["Cycle"])
        trace = cycles[cycle]
        if trace and t == trace[-1][0]:
            _, former_v, former_discharge = trace[-1]
            require(previous_program_time[cycle] == clock and abs(v - former_v) <= Q("0.001")
                    and abs(-i - former_discharge) <= Q("0.001"), "bounded zero-duration logger tie")
            tied += 1
            voltage_changes += v != former_v
        trace.append((t, v, -i))
        previous_program_time[cycle] = clock
    for rows in cycles.values():
        require(len(rows) > 1 and rows[0][0] == 0 and all(a[0] <= b[0] for a, b in pairwise(rows)), "ordered loaded step clock")
    return cycles, tied, voltage_changes


def source_read(archive, plan, manifest, levels):
    roles = {}
    samples = tied = voltage_changes = 0
    with ZipFile(archive) as bundle:
        for ref in manifest["members"]:
            cell, temp, rate = [ref[key] for key in ("cell", "temperature_C", "rate_C")]
            require((rate == 1 and cell in DONORS or rate == 2 and cell in TARGETS)
                    and temp in plan["temperature_C"], "admitted rate-specific specimen")
            raw = bundle.read(ref["member"])
            require(len(raw) == ref["bytes"] and sha256(raw).hexdigest() == ref["sha256"], "exact publisher member")
            cycles, ties, changes = sampled_steps(raw, Q(rate * plan["nominal_capacity_Ah"]))
            required = {1} if (cell, temp) == (796, 25) else {1, 2}
            require(set(cycles) == required and (cell, temp) not in roles, "unchanged published repeat availability")
            roles[cell, temp] = {cycle: endpoints(points, levels) for cycle, points in cycles.items()}
            samples += sum(map(len, cycles.values()))
            tied += ties
            voltage_changes += changes
    require(set(roles) == set(product((*DONORS, *TARGETS), plan["temperature_C"])), "all 24 temperature and cell roles")
    return roles, samples, tied, voltage_changes


def band(cycles, cutoff, offset):
    values = [(record[cutoff + offset].work, record[cutoff - offset].work) for record in cycles]
    if any(None in pair for pair in values):
        return None
    require(all(a <= b for a, b in values), "positive work and ordered first-crossing endpoints")
    return min(a for a, _ in values), max(b for _, b in values)


def pair(roles, donor, target, cold, cutoff, offset):
    groups = [roles[key] for key in ((donor, 25), (donor, cold), (target, 25), (target, cold))]
    estimates = {}
    for repeat in (1, 2):
        if any(repeat not in group for group in groups):
            estimates[str(repeat)] = {"status": "cycle_absent"}
        else:
            estimates[str(repeat)] = forecast([g[repeat][cutoff] for g in groups])
    return {"donor": donor, "target": target, "cycles": estimates,
            "cycle_one_offset_error_Wh": error_range([band([g[1]], cutoff, offset) for g in groups]),
            "either_cycle_and_offset_error_Wh": error_range([band(g.values(), cutoff, offset) for g in groups])}


def summary(rows, cycle):
    complete = [r for r in rows if r["cycles"][cycle]["status"] == "complete"]
    scores = [r["cycles"][cycle] for r in complete]
    by_target = {}
    for target in TARGETS:
        values = [r["cycles"][cycle]["error_Wh"] for r in complete if r["target"] == target]
        by_target[str(target)] = sum(values) / len(values) if values else None
    over = [r for r in scores if r["error_Wh"] > 0]
    splits = [r for r in over if "reach_Wh" in r]
    return {"complete_pairs": len(complete), "overestimates": len(over),
            "overestimates_with_positive_charge_factors": len(splits),
            "reach_dominates_overestimates": sum(r["reach_dominates"] for r in splits),
            "mean_error_Wh": sum(r["error_Wh"] for r in scores) / len(scores) if scores else None,
            "mean_reach_Wh_on_split_overestimates": sum(r["reach_Wh"] for r in splits) / len(splits) if splits else None,
            "mean_voltage_Wh_on_split_overestimates": sum(r["voltage_Wh"] for r in splits) / len(splits) if splits else None,
            "target_mean_error_Wh": by_target}


def study(archive, plan, manifest, pin):
    offset = Q(plan["offset_V"])
    levels = {Q(name) + sign * offset for name, sign in product(plan["cutoffs_V"], (-1, 0, 1))}
    source, samples, tied, voltage_changes = source_read(archive, plan, manifest, levels)
    by_cold = {}
    for cold, name in product((0, 10), plan["cutoffs_V"]):
        rows = [pair(source, donor, target, cold, Q(name), offset) for donor, target in product(DONORS, TARGETS)]
        band_names = ("cycle_one_offset_error_Wh", "either_cycle_and_offset_error_Wh")
        by_cold.setdefault(str(cold), {})[name] = {"rows": rows, "first": summary(rows, "1"), "second": summary(rows, "2"),
            "robust_overestimates": {label: sum(r[label] is not None and r[label][0] > 0 for r in rows) for label in band_names}}
    flagship = plan["primary"]
    headline = by_cold[str(flagship["cold_C"])][flagship["cutoff_V"]]["first"]
    ok = all(value is not None and value > 0 for value in headline["target_mean_error_Wh"].values()) and (
        2 * headline["reach_dominates_overestimates"] > headline["overestimates"])
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin, "discharge_samples": samples,
            "discharges": sum(map(len, source.values())), "primary_criterion_met": ok,
            "clock_ties": {"count": tied, "voltage_changes": voltage_changes, "elapsed_seconds": 0},
            "missing_repeats": [{"cell": 796, "temperature_C": 25, "cycle": 2}], "by_cold_C": by_cold}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "capture", "replay"))
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--freeze-sha256")
    args = parser.parse_args()
    plan, manifest = [load(HERE / file) for file in ("protocol.json", "source-manifest.json")]
    require(manifest["dataset_doi"] == plan["dataset_doi"], "matching archive DOI")
    bind(args.archive, manifest)
    freeze = HERE / "freeze.json"
    payload = {"version": plan["version"], "before_first_warwick_scores": True,
                "files_sha256": {p: digest(HERE / p) for p in FILES}}

    def encode(data):
        return (json.dumps(data, default=str, sort_keys=True, separators=(",", ":")) + "\n").encode()

    if args.action == "freeze":
        with freeze.open("xb") as writer:
            writer.write(encode(payload))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == payload, "external pin and unchanged study")
    out = HERE / "results"
    if args.action == "capture":
        out.mkdir()

    def keep(file, data):
        path, body = out / file, encode(data)
        if args.action == "capture":
            with path.open("xb") as writer:
                writer.write(body)
        else:
            require(path.read_bytes() == body, f"byte-identical {file}")

    keep("first-attempt.json", {"exclusive": True, "freeze_sha256": pin})
    report = study(args.archive, plan, manifest, pin)
    keep("study.json", report)
    print(json.dumps({"status": "PASS", "primary_criterion_met": report["primary_criterion_met"],
                      "discharges": report["discharges"], "study_sha256": digest(out / "study.json")}))


if __name__ == "__main__":
    main()
