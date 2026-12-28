"""Independently read landmarks and verify charge supports and curve fits."""

import argparse
from bisect import bisect_left
from collections import defaultdict
import csv
from fractions import Fraction as Q
import gzip
from itertools import groupby, pairwise

from run_alignment import OWNER, TAPE, admit, bind, encode, need, recorded
from audit_pool import dyadic


def independent_landmarks(plan, pulse_set, counts):
    tape = defaultdict(list)
    with gzip.open(OWNER / TAPE, "rt", encoding="ascii", newline="") as stream:
        records = csv.reader(stream)
        need(next(records) == ["rest_label_minutes", "source_row", "time_s_hex", "current_A_hex", "voltage_V_hex"],
             "expected raw electrical columns")
        for label, row, t, i, v in records:
            line = tape[int(label)]
            need(int(row) == len(line), "kept source sample order")
            line.append((dyadic(t), -dyadic(i), 1000 * dyadic(v)))
    need({str(k): len(f) for k, f in tape.items()} == counts, "all original current rows")
    marks, absent = [], []
    for label, values in tape.items():
        clock, amps, volts = zip(*values, strict=True)
        need(clock[0] == 0 and all(b > a for a, b in pairwise(clock)), "exact sample clock")
        active = [list(run) for is_active, run in groupby(range(len(amps)), key=lambda i: amps[i] >= Q(1, 2))
                  if is_active]
        source = [p for p in pulse_set["pulses"] if p["rest_label_min"] == label]
        need([(r[0], r[-1]) for r in active] == [(p["source_first"], p["source_last"]) for p in source],
             "independent reconstruction of every pulse")
        runs = []
        for at_rest, items in groupby(range(len(amps)), key=lambda i: abs(amps[i]) <= Q(plan["rest_abs_current_ceiling_A"])):
            part = list(items)
            if at_rest:
                runs.append((part[0], part[-1] + 1))
        center = width = Q(0)
        charges = [(center, width)]
        for j in range(1, len(amps)):
            dt = (clock[j] - clock[j - 1]) * 1000 / 3600
            center += (amps[j] + amps[j - 1]) * dt / 2
            width += abs(amps[j] - amps[j - 1]) * dt / 2
            charges.append((center, width))
        for ordinal, pulse in enumerate(active, 1):
            stop = active[ordinal][0] if ordinal < len(active) else len(amps)
            selected = next(((lo, min(hi, stop)) for lo, hi in runs if pulse[-1] < lo < stop), None)
            for delay in plan["delays_seconds"]:
                first = selected[0] if selected is not None else None
                card = {"label_min": label, "pulse": ordinal, "delay_s": delay, "rest_row": first}
                if selected is None:
                    absent.append(card)
                    continue
                start, end = selected
                row = bisect_left(clock, clock[start] + delay, start, end)
                if row == end:
                    absent.append(card)
                    continue
                a, b = charges[row]
                marks.append(card | {"row": row, "time_s": clock[row], "elapsed_rest_s": clock[row] - clock[start],
                                     "voltage_mV": volts[row], "integrated_mAh": (a - b, a + b)})
    return sorted(marks, key=lambda x: (x["label_min"], x["row"], x["delay_s"])), absent


def inequalities(samples, labels, epsilon, rate):
    by_trace, by_delay = defaultdict(list), defaultdict(list)
    for node, row in enumerate(samples, len(labels)):
        by_trace[row["label_min"]].append((node, *row["integrated_mAh"]))
        by_delay[row["delay_s"]].append((row["voltage_mV"], node))
    edges = {}
    for file, label in enumerate(labels):
        path = [(file, Q(0), Q(0)), *by_trace[label]]
        for (i, L, U), (j, lo, hi) in pairwise(path):
            edges[i, j], edges[j, i] = lo - L, U - hi
    for records in by_delay.values():
        ordered = sorted(records)
        voltages = [voltage for voltage, _ in ordered]
        for high, j in ordered:
            stop = bisect_left(voltages, high - 2 * epsilon)
            for low, i in ordered[:stop]:
                bound = (high - low - 2 * epsilon) / rate if rate else Q(0)
                edges[j, i] = max(bound, edges.get((j, i), bound))
    return edges


def curve(values, samples, files, epsilon, rate):
    by_delay = defaultdict(list)
    for q, row in zip(values[files:], samples, strict=True):
        by_delay[row["delay_s"]].append((q, row["voltage_mV"]))
    verified = 0
    for rows in by_delay.values():
        for q, measured in rows:
            predicted = max(v - epsilon - rate * max(q - previous, 0) for previous, v in rows)
            need(abs(predicted - measured) <= epsilon, "attaining finite-rest curve")
            verified += 1
    return verified


def check_graph(records, edges, samples, files, epsilon, rate):
    n = files + len(samples)
    if records["status"] == "excluded":
        cycle = records["positive_cycle"]
        need(bool(cycle) and len(set(cycle)) == len(cycle)
             and sum(edges[a, b] for a, b in zip(cycle, cycle[1:] + cycle[:1], strict=True)) > 0,
             "strictly positive under independent charge and voltage edges")
        return 0, 0, 0
    need(records["status"] == "feasible", "known graph outcome")
    potentials = [list(map(Q, row)) for row in records["origin_potentials_mAh"]]
    certificates = records["tight_origin_paths"]
    need(len(potentials) == len(certificates) == files, "one feasible potential per origin")
    for i, (coordinates, support) in enumerate(zip(potentials, certificates, strict=True)):
        need(len(coordinates) == n and coordinates[i] == 0 and len(support) == files
             and all(coordinates[v] - coordinates[u] >= w for (u, v), w in edges.items()),
             "feasible complete charge potential")
        for j, path in enumerate(support):
            need(path and path[0] == i and path[-1] == j and len(set(path)) == len(path)
                 and sum(edges[a, b] for a, b in pairwise(path)) == coordinates[j],
                 "tight supported pairwise starting-charge bound")
    lower = max(max(row[:files]) for row in potentials)
    upper, at = max((-min(row[:files]), i) for i, row in enumerate(potentials))
    minimum = [max(col) for col in zip(*potentials, strict=True)]
    wide = potentials[at]
    need(list(map(Q, records["offset_span_mAh"])) == [lower, upper]
         and max(minimum[:files]) - min(minimum[:files]) == lower
         and max(wide[:files]) - min(wide[:files]) == upper, "sharp attained starting-charge span")
    physical = curve(minimum, samples, files, epsilon, rate) + curve(wide, samples, files, epsilon, rate) if rate else 0
    return files * len(edges), files * files, physical


def audit(plan, scope, pulse_set, pool, joint, outcome, pin):
    labels = scope["labels_minutes"]
    samples, absent = independent_landmarks(plan, pulse_set, pool["samples_by_record"])
    need(outcome["study"] == plan["study"] and outcome["freeze_sha256"] == pin and outcome["labels_minutes"] == labels
         and encode(outcome["samples"]) == encode(samples) and outcome["unavailable_landmarks"] == absent,
         "same independently selected and settled landmarks")
    by_delay = {str(d): [item for item in samples if item["delay_s"] == d] for d in plan["delays_seconds"]}
    by_delay["joint_delays"] = samples
    need(set(outcome["cases"]) == set(by_delay), "all observation roles")
    stats = {"cases": 0, "positive_cycles": 0, "potential_edge_checks": 0,
             "pair_certificate_paths": 0, "finite_voltage_witness_values": 0}
    finite = []
    for role, cases in outcome["cases"].items():
        need(set(cases) == set(plan["voltage_error_halfwidth_mV"]), "every error halfwidth")
        for eps, models in cases.items():
            need(set(models) == set(plan["model_roles"]), "both voltage models")
            for kind, result in models.items():
                rate = Q(plan["finite_maximum_droop_mV_per_mAh"]) if kind == "finite_droop" else None
                landmarks = by_delay[role]
                edges = inequalities(landmarks, labels, Q(eps), rate)
                edge_count, paths, volts = check_graph(result, edges, landmarks, len(labels), Q(eps), rate)
                stats["cases"] += 1
                stats["positive_cycles"] += result["status"] == "excluded"
                stats["potential_edge_checks"] += edge_count
                stats["pair_certificate_paths"] += paths
                stats["finite_voltage_witness_values"] += volts
                if role == "joint_delays" and rate and volts:
                    finite.append((Q(result["offset_span_mAh"][1]), Q(eps), result["offset_span_mAh"]))
    for role in by_delay:
        for eps in plan["voltage_error_halfwidth_mV"]:
            box = outcome["cases"][role][eps]
            if box["finite_droop"]["status"] == "feasible":
                a, b = map(Q, box["finite_droop"]["offset_span_mAh"])
                need(box["order_relaxation"]["status"] == "feasible", "finite feasibility implies order feasibility")
                c, d = map(Q, box["order_relaxation"]["offset_span_mAh"])
                need(c <= a <= b <= d, "finite charge spans inside the order relaxation")
    necessary = {name: Q(card["directed"]["outer"]["minimum_offset_span_mAh"])
                 for name, card in joint["models"]["local_rate_cap"].items()}
    comparison = outcome["local_cap_reference_comparison"]
    need({k: Q(v) for k, v in comparison["slope_necessary_lower_spans_mAh"].items()} == necessary,
         "same prior slope-model necessary starting spans")
    if finite:
        upper, selected, span = min(finite)
        need(Q(comparison["voltage_fit"]["halfwidth_mV"]) == selected and comparison["voltage_fit"]["span_mAh"] == span
             and comparison["excluded_local_cap_reference_families"] == sorted(r for r, v in necessary.items() if v > upper),
             "conditional incompatibility with original local-cap slope references")
    else:
        need(comparison["voltage_fit"] is None, "no constructive registered joint voltage fit")
    return {"status": "PASS", "independently_parsed_current_rows": sum(pool["samples_by_record"].values()),
            "landmarks": len(samples), "unavailable": len(absent)} | stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan, scope, _, pulse_set, pool, joint, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    outcome = recorded(marker, args.study_sha256)
    result = audit(plan, scope, pulse_set, pool, joint, outcome, args.freeze_sha256)
    print(encode(result | {"study_sha256": args.study_sha256}).decode(), end="")
