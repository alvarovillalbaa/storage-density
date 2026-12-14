"""Independently verify raw landmarks, excluded bands and finite-voltage fits."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
from itertools import pairwise, permutations
from pathlib import Path

from run_m50 import LAB, admit, bind, encode, need, recorded
from audit_alignment import check_graph, inequalities


def reconstruction(plan, source):
    points, counted = [], 0
    for entry in source["files"]:
        path = LAB / "source" / entry["filename"]
        cell = Path(entry["filename"]).stem[-2:]
        with path.open(newline="") as stream:
            rows = csv.reader(stream, strict=True)
            header = next(row for row in rows if row[0] == "Rec")
            column = {name: index for index, name in enumerate(header)}
            steps = defaultdict(list)
            for ordinal, row in enumerate(rows, 1):
                need(int(row[column["Rec"]]) == ordinal, "literal chronological row indices")
                keys = ["Test Time [s]", "Step Time [s]", "Current [A]", "Voltage [V]"]
                fields = tuple(Q(row[column[k]]) for k in keys)
                steps[int(row[column["Step"]])].append(fields + (row[column["Md"]],))
                counted += 1
        for step in plan["discharge_steps"]:
            run, rest = steps[step], steps[step + 1]
            need(all(r[2] > 0 and r[4] == "D" for r in run)
                 and all(r[2] == 0 and r[4] in ("R", "SBr") for r in rest)
                 and rest[-1][1] == 7200, "complete discharge with recorded zero-current rest")
            center = width = Q(0)
            joined = run + rest
            bounds = [(center, width)]
            for left, right in pairwise(joined):
                dt = (right[0] - left[0]) / Q(18, 5)
                need(dt >= 0, "nonnegative elapsed test time")
                center += dt * (left[2] + right[2]) / 2
                width += dt * abs(right[2] - left[2]) / 2
                bounds.append((center - width, center + width))
            for delay in plan["delays_s"]:
                j = sum(row[1] - rest[0][1] < delay for row in rest)
                target = rest[j]
                elapsed = target[1] - rest[0][1]
                need(delay <= elapsed <= delay + Q(plan["maximum_landmark_lag_s"]) and j > 0
                     and all(r[1] - rest[0][1] < delay for r in rest[:j]), "literal first eligible rest row")
                points.append({"label_min": f"{cell}/{step}", "cell": cell, "discharge_step": step,
                               "delay_s": delay, "elapsed_s": elapsed, "test_s": target[0],
                               "voltage_mV": 1000 * target[3], "integrated_mAh": bounds[len(run) + j]})
    return points, counted


def lower_proof(proof, bound, span_edges, labels, rows, rate):
    if proof is None:
        need(bound == 0, "nonnegative voltage allowance floor")
        return 0
    cycle = proof["cycle"]
    probe = Q(proof["probe_halfwidth_mV"])
    size = len(labels) + len(rows)
    need(0 <= probe < bound and len(cycle) == len(set(cycle)) and len(cycle) > 1
         and all(type(i) is int and 0 <= i < size for i in cycle), "strictly excluded simple cycle")
    peak = max(r["voltage_mV"] for r in rows) - min(r["voltage_mV"] for r in rows)
    current = inequalities(rows, labels, peak, None) | span_edges
    gaps = []
    weight = Q(0)
    for (a, b), kind in zip(pairwise(cycle + cycle[:1]), proof["edge_roles"], strict=True):
        if kind == "current":
            need((a, b) in current, "declared current or starting-span link")
            weight += current[a, b]
        else:
            need(min(a, b) >= len(labels) and kind == "voltage", "valid voltage endpoints")
            x, y = rows[a - len(labels)], rows[b - len(labels)]
            gap = x["voltage_mV"] - y["voltage_mV"]
            need(gap > 2 * probe and x["delay_s"] == y["delay_s"], "active voltage edge at the same delay")
            gaps.append(gap)
            if rate:
                weight += (gap - 2 * probe) / rate
    need(gaps and weight > 0, "strict cycle preserves a valid exclusion")
    disappears = min(gaps) / 2
    root = probe + weight * rate / (2 * len(gaps)) if rate else None
    need(proof["first_disappearance_mV"] == str(disappears)
         and proof["zero_cycle_weight_mV"] == (str(root) if rate else None)
         and Q(proof["necessary_halfwidth_mV"]) == bound == min(root or disappears, disappears),
         "certified first cycle event")
    return len(cycle)


def audit(plan, source, rate, span, reference, study, pin):
    rows, raw_count = reconstruction(plan, source)
    models = {"order_relaxation": None, "finite_droop": rate}
    caps = {"common_origin": Q(0), "gitt_finite_span": span}
    need(study["study"] == plan["study"] and study["freeze_sha256"] == pin
         and encode(rows) == encode(study["samples"])
         and Q(study["gitt_tolerance_mV"]) == reference and Q(study["gitt_finite_span_mAh"]) == span
         and Q(study["maximum_droop_mV_per_mAh"]) == rate, "independent reconstruction and inherited assumptions")
    groups = {cell: [r for r in rows if r["cell"] == cell] for cell in plan["cells"]}
    groups["pooled"] = rows
    need(set(study["cases"]) == set(groups), "all cells and pooled cohort")
    counts = defaultdict(int)
    for group, points in groups.items():
        labels = list(dict.fromkeys(r["label_min"] for r in points))
        cards = study["cases"][group]
        need(set(cards) == set(caps), "both registered starting-charge cases")
        for cap, maximum in caps.items():
            edges = {edge: -maximum for edge in permutations(range(len(labels)), 2)}
            need(set(cards[cap]) == set(models), "both inherited voltage models")
            for model, droop in models.items():
                card = cards[cap][model]
                lo, hi = map(Q, card["halfwidth_mV"])
                limit = Q(plan["initial_feasible_halfwidth_mV"])
                need(0 <= lo <= hi <= limit and hi - lo <= limit / 2 ** plan["bisection_steps"],
                     "valid threshold enclosure")
                relation = "compatible" if hi <= reference else "excluded" if lo > reference else "unresolved"
                need(card["at_gitt_reference"] == relation, "relation to inherited voltage allowance")
                counts["cycle_edges"] += lower_proof(card["lower_certificate"], lo, edges, labels, points, droop)
                potential = inequalities(points, labels, hi, droop) | edges
                fit = card["upper_fit"]
                need(fit["status"] == "feasible" and Q(fit["offset_span_mAh"][1]) <= maximum,
                     "upper witness respects initial-charge cap")
                n, paths, curve = check_graph(fit, potential, points, len(labels), hi, droop)
                counts["potential_edges"] += n
                counts["tight_paths"] += paths
                counts["voltage_witness_values"] += curve
                counts["exact_thresholds"] += lo == hi
                counts["cases"] += 1
    return {"status": "PASS", "raw_rows": raw_count, "rest_landmarks": len(rows)} | counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    *data, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    outcome = recorded(marker, args.study_sha256)
    report = audit(*data, outcome, args.freeze_sha256)
    print(encode(report | {"study_sha256": args.study_sha256}).decode(), end="")
