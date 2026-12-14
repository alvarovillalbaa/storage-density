"""Independently verify threshold exclusion and feasibility certificates."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from itertools import pairwise

from run_threshold import admit, bind, encode, need, recorded
from audit_alignment import check_graph, independent_landmarks, inequalities


def current_edges(samples, labels):
    paths = defaultdict(list)
    for node, row in enumerate(samples, len(labels)):
        paths[row["label_min"]].append((node, *row["integrated_mAh"]))
    edges = {}
    for file, label in enumerate(labels):
        for (u, a, b), (v, c, d) in pairwise([(file, Q(0), Q(0)), *paths[label]]):
            edges[u, v], edges[v, u] = c - a, b - d
    return edges


def check_lower(lower, proof, samples, labels, rate):
    if proof is None:
        need(lower == 0, "zero lower bound uses nonnegative allowance")
        return 0
    cycle = proof["cycle"]
    probe = Q(proof["probe_halfwidth_mV"])
    n = len(samples) + len(labels)
    need(0 <= probe < lower and len(cycle) >= 2 and len(cycle) == len(set(cycle))
         and all(type(k) is int and 0 <= k < n for k in cycle), "proper lower-bound cycle")
    current = current_edges(samples, labels)
    weight, gaps = Q(0), []
    for (u, v), role in zip(pairwise(cycle + cycle[:1]), proof["edge_roles"], strict=True):
        if role == "current":
            need((u, v) in current, "consecutive trajectory nodes")
            weight += current[u, v]
        else:
            need(role == "voltage" and min(u, v) >= len(labels), "valid voltage nodes")
            high, low = samples[u - len(labels)], samples[v - len(labels)]
            gap = high["voltage_mV"] - low["voltage_mV"]
            need(high["delay_s"] == low["delay_s"] and gap > 2 * probe, "active equal-delay voltage constraint")
            gaps.append(gap)
            if rate:
                weight += (gap - 2 * probe) / rate
    need(gaps and weight > 0, "strict positive cycle at probe")
    disappearance = min(gaps) / 2
    zero = probe + weight * rate / (2 * len(gaps)) if rate else None
    need(Q(proof["first_disappearance_mV"]) == disappearance
         and proof["zero_cycle_weight_mV"] == (str(zero) if rate else None)
         and lower == Q(proof["necessary_halfwidth_mV"]) == min(disappearance, zero or disappearance),
         "lower bound proved through the first cycle event")
    return len(cycle)


def audit(plan, previous, scope, pulse_set, pool, prior, study, pin):
    labels = scope["labels_minutes"]
    rows, absent = independent_landmarks(previous, pulse_set, pool["samples_by_record"])
    need(not absent and encode(rows) == encode(prior["samples"]), "independent literal landmark reconstruction")
    groups = {"all_landmarks": rows, "preterminal_control": [r for r in rows if r["pulse"] != plan["terminal_pulse"]]}
    held = [r for r in rows if r["pulse"] == plan["terminal_pulse"]]
    need(study["study"] == plan["study"] and study["freeze_sha256"] == pin and study["labels_minutes"] == labels
         and set(study["cohorts"]) == set(groups) and encode(study["terminal_landmarks"]) == encode(held)
         and {(r["label_min"], r["delay_s"]) for r in held}
         == {(label, delay) for label in labels for delay in previous["delays_seconds"]}
         and len(held) == len(labels) * len(previous["delays_seconds"]), "same paired cohorts")
    rates = {"order_relaxation": None, "finite_droop": Q(previous["finite_maximum_droop_mV_per_mAh"])}
    counts = {"lower_cycle_edges": 0, "upper_potential_edges": 0,
              "tight_offset_paths": 0, "finite_voltage_witness_values": 0}
    limits = {}
    for group, samples in groups.items():
        result = study["cohorts"][group]
        need(result["landmarks"] == len(samples) and set(result["models"]) == set(rates), "complete registered models")
        limits[group] = {}
        for model, rate in rates.items():
            card = result["models"][model]
            lo, hi = map(Q, card["halfwidth_mV"])
            cap = Q(plan["initial_feasible_halfwidth_mV"])
            need(0 <= lo <= hi <= cap and hi - lo <= cap / (2 ** plan["bisection_steps"]),
                 "valid threshold bracket at registered precision")
            counts["lower_cycle_edges"] += check_lower(lo, card["lower_certificate"], samples, labels, rate)
            need(card["upper_fit"]["status"] == "feasible", "feasible at certified upper bound")
            graph = inequalities(samples, labels, hi, rate)
            edges, paths, witnesses = check_graph(card["upper_fit"], graph, samples, len(labels), hi, rate)
            counts["upper_potential_edges"] += edges
            counts["tight_offset_paths"] += paths
            counts["finite_voltage_witness_values"] += witnesses
            limits[group][model] = (lo, hi)
        need(limits[group]["order_relaxation"][0] <= limits[group]["finite_droop"][1],
             "finite droop implies relaxed order")
    need(set(study["terminal_effect"]) == set(rates), "both terminal effects")
    for model in rates:
        lo, hi = limits["all_landmarks"][model]
        a, b = limits["preterminal_control"][model]
        card = study["terminal_effect"][model]
        need(a <= hi and list(map(Q, card["increase_mV"])) == [max(Q(0), lo - b), hi - a]
             and card["joint_addback_excluded_at_control_upper"] is (lo > b), "paired terminal comparison")
    return {"status": "PASS", "independently_parsed_current_rows": sum(pool["samples_by_record"].values()),
            "landmarks": len(rows), "terminal_landmarks": len(held), "certified_thresholds": limits} | counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan, previous, scope, pulse_set, pool, prior, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    study = recorded(marker, args.study_sha256)
    result = audit(plan, previous, scope, pulse_set, pool, prior, study, args.freeze_sha256)
    print(encode(result | {"study_sha256": args.study_sha256}).decode(), end="")
