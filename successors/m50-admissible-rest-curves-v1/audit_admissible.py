"""Check exact support exclusions and the attaining charge/voltage witnesses."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise, permutations, product

from run_admissible import admit, bind, encode, need, recorded
from audit_m50 import reconstruction


def possible(records, cal, test, a, b, span, rate, fixed):
    nodes = {label: (2*i, 2*i+1) for i, label in enumerate(records)}
    zero = 2 * len(nodes)
    d = [[None] * (zero+1) for _ in range(zero+1)]
    for i in range(zero+1):
        d[i][i] = Q(0)

    def edge(i, j, n):
        if d[i][j] is None or d[i][j] < n:
            d[i][j] = n

    for label, ((lo, hi), volts) in records.items():
        o, i = nodes[label]
        edge(o, i, lo)
        edge(i, o, -hi)
        for name, (other, j) in nodes.items():
            edge(o, other, -span)
            if name == label:
                continue
            epsilon = (a if label in cal else b) + (a if name in cal else b)
            for delay, v in volts.items():
                gap = v - records[name][1][delay] - epsilon
                if gap > 0:
                    edge(i, j, gap / rate)
    for name, p in fixed.items():
        for i, x in zip(nodes[name], p, strict=True):
            edge(zero, i, x)
            edge(i, zero, -x)

    for k in range(zero+1):
        for i in range(zero+1):
            if d[i][k] is not None:
                for j, weight in enumerate(d[k]):
                    if weight is not None:
                        edge(i, j, d[i][k] + weight)
        if any(d[i][i] > 0 for i in range(zero+1)):
            return False

    targets = [nodes[name][1] for name in test]
    among_tests = max(d[i][j] for i, j in product(targets, repeat=2))
    # A simple support cycle uses at most one new edge out of the lower anchor
    # and one into the upper anchor. All remaining portions use the closure.
    if fixed:
        ordered = sorted(cal, key=lambda name: fixed[name][1])
        anchors = [(ordered[0], ordered[-1])]
    else:
        anchors = permutations(cal, 2)
    for left, right in anchors:
        lo, hi = nodes[left][1], nodes[right][1]
        if (max(d[t][lo] for t in targets) <= 0 and max(d[hi][t] for t in targets) <= 0
                and d[hi][lo] + among_tests <= 0):
            return True
    return False


def literal_witness(result, records, train, test, eps, span, rate, fixed):
    placements = {label: (Q(row["offset_mAh"]), Q(row["charge_mAh"])) for label, row in result["placements"].items()}
    need(set(placements) == set(records) and all(placements[name] == xy for name, xy in fixed.items()),
         "complete placements and unchanged fixed training alignment")
    origins, charges = (dict(zip(placements, col, strict=True)) for col in zip(*placements.values(), strict=True))
    need(max(origins.values()) - min(origins.values()) <= span
         and all(q[0] <= charges[n] - origins[n] <= q[1] for n, (q, _) in records.items()),
         "simultaneous starting offset and current interval witness")
    lo, hi = min(charges[n] for n in train), max(charges[n] for n in train)
    need(all(lo <= charges[n] <= hi for n in test), "all held-out charges in the training hull")
    curves = {int(delay): [tuple(map(Q, p)) for p in knots] for delay, knots in result["voltage_knots_mV"].items()}
    need(set(curves) == set(next(iter(records.values()))[1]), "one attaining curve at each delay")
    values = 0
    for delay, knots in curves.items():
        need([q for q, _ in knots] == sorted(set(charges.values()))
             and all(0 <= a - b <= (y - x) * rate for (x, a), (y, b) in pairwise(knots)),
             "literal knots attain monotone finite droop")
        v = dict(knots)
        for label, (_, volts) in records.items():
            need(abs(volts[delay] - v[charges[label]]) <= eps[0 if label in train else 1],
                 "literal curve fits the registered voltage halfwidth")
            values += 1
    return values


def audit(protocol, old, source, rate, span, reference, baseline, earlier, result, pin):
    rows, source_count = reconstruction(old, source)
    need(encode(rows) == encode(baseline["samples"]), "independently reconstructed source landmarks")
    need(result["study"] == protocol["study"] and result["freeze_sha256"] == pin
         and result["landmarks"] == len(rows) == 24 and set(result["folds"]) == set(protocol["cells"])
         and (Q(result["starting_span_mAh"]), Q(result["gitt_voltage_halfwidth_mV"]), Q(result["maximum_droop_mV_per_mAh"]))
         == (span, reference, rate), "same model limits and measured arms")
    records = {}
    for r in rows:
        current, volts = records.setdefault(r["label_min"], (tuple(r["integrated_mAh"]), {}))
        need(tuple(r["integrated_mAh"]) == current, "one integrated discharge charge for both rest delays")
        volts[r["delay_s"]] = r["voltage_mV"]
    resolution, maximum = Q(protocol["bracket_width_mV"]), Q(protocol["maximum_halfwidth_mV"])
    verified = certificates = witness_readings = 0
    scores = {}
    for cell in protocol["cells"]:
        fold, prior = result["folds"][cell], earlier["folds"][cell]
        cal = [name for name in records if not name.startswith(cell + "/")]
        test = [name for name in records if name not in cal]
        need(cal == prior["training_labels"] and len(cal) == 8 and len(test) == 4, "disjoint training and test cells")
        vectors = [list(map(Q, row)) for row in prior["training_fit"]["upper_fit"]["origin_potentials_mAh"]]
        anchor = {label: (max(row[i] for row in vectors), max(row[len(cal)+2*i] for row in vectors))
                  for i, label in enumerate(cal)}
        need({label: tuple(map(Q, values)) for label, values in fold["training_origin_and_charge_mAh"].items()} == anchor,
             "pinned training alignment verified")
        fixed_eps = Q(fold["prior_training_minimum_mV"])
        need([fixed_eps, fixed_eps] == list(map(Q, prior["training_fit"]["halfwidth_mV"])), "exact inherited training minimum")
        ranges = {d: sorted(records[n][1][d] for n in cal) for d in old["delays_s"]}
        gap = max(Q(0), *(max(ranges[d][0] - v, v - ranges[d][-1]) for n in test for d, v in records[n][1].items()))
        need(gap == Q(fold["training_to_test_range_gap_mV"]), "exact training voltage range gap")
        need(set(fold["arms"]) == set(protocol["placement_arms"]), "all placement arms")
        scores[cell] = {}
        for name, arm in fold["arms"].items():
            fixed = anchor if name == "fixed_training_coordinates" else {}

            def confirm(train_eps, test_eps):
                return train_eps + test_eps >= gap and possible(records, cal, test, train_eps, test_eps, span, rate, fixed)

            compatible = confirm(fixed_eps, reference)
            need(arm["fit_at_unrelaxed_training_and_gitt_reference"] is compatible, "independent inherited reference decision")
            scores[cell][name] = compatible
            for target, floor, allowances in (
                ("minimum_test_halfwidth", max(Q(0), gap - fixed_eps), lambda e: (fixed_eps, e)),
                ("minimum_training_halfwidth_at_gitt_reference", max(fixed_eps, gap - reference), lambda e: (e, reference)),
            ):
                card = arm[target]
                if card["status"] == "excluded_at_maximum":
                    need(Q(card["maximum_halfwidth_mV"]) == maximum and not confirm(*allowances(maximum)),
                         "independent exclusion at the registered maximum")
                    continue
                lo, hi = map(Q, card["halfwidth_mV"])
                need(card["status"] == "feasible" and floor <= lo <= hi <= maximum and hi - lo <= resolution,
                     "bounded bracket at the registered resolution")
                if card["lower_inclusive"]:
                    need(lo == hi == floor, "attained universal lower bound")
                else:
                    need(not confirm(*allowances(lo)), "independently excluded lower endpoint")
                certificates += 1
                witness_readings += literal_witness(card, records, cal, test, allowances(hi), span, rate, fixed)
                verified += 1
    return {"status": "PASS", "source_rows_reconstructed": source_count, "landmarks": len(rows),
            "verified_brackets": verified, "independent_lower_certificates": certificates,
            "literal_voltage_witnesses": witness_readings, "at_inherited_reference": scores}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    *inputs, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    result = recorded(marker, args.study_sha256)
    report = audit(*inputs, result, args.freeze_sha256)
    print(encode(report | {"study_sha256": args.study_sha256}).decode(), end="")
