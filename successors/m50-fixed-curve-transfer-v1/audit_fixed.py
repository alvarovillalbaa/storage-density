"""Reconstruct source rows and audit both fixed-curve transfer scores."""

import argparse
from fractions import Fraction as Q
from itertools import pairwise, permutations

from run_fixed import admit, bind, encode, need, recorded
from audit_m50 import check_graph, inequalities, lower_proof, reconstruction


def evaluate(knots, x):
    for (a, v), (b, w) in pairwise(knots):
        if a <= x <= b:
            return ((b - x) * v + (x - a) * w) / (b - a)
    raise ValueError("charge outside independent interpolation support")


def jointly_possible(curves, domain, readings, anchors, span, eps):
    base_min, base_max = max(anchors) - span, min(anchors)
    knots = sorted({*domain, *(x for curve in curves.values() for x, _ in curve if domain[0] < x < domain[1])})
    for lo, hi, volts in readings.values():
        feasible = []
        for left, right in pairwise(knots):
            a, b = left, right
            if eps is not None:
                for delay, voltage in volts.items():
                    upper, lower = (evaluate(curves[delay], x) for x in (left, right))
                    if upper < voltage - eps or lower > voltage + eps:
                        break
                    if upper != lower:
                        step = (right - left) / (upper - lower)
                        a = max(a, left + (upper - voltage - eps) * step)
                        b = min(b, left + (upper - voltage + eps) * step)
                else:
                    if a <= b:
                        feasible.append((a, b))
                continue
            feasible.append((a, b))
        if not feasible:
            return False
        # Every feasible charge set is an interval by continuity and monotonicity.
        base_min = max(base_min, feasible[0][0] - hi - span)
        base_max = min(base_max, feasible[-1][1] - lo)
    return base_min <= base_max


def audit(protocol, old, source, rate, span, reference, baseline, outcome, pin):
    rows, count = reconstruction(old, source)
    need(encode(rows) == encode(baseline["samples"]), "independent current integration reproduces parent samples")
    cells = protocol["cells"]
    need(outcome["study"] == protocol["study"] and outcome["freeze_sha256"] == pin and outcome["cells"] == cells
         and outcome["archived_landmarks"] == len(rows) == 24 and set(outcome["folds"]) == set(cells)
         and Q(outcome["maximum_droop_mV_per_mAh"]) == rate and Q(outcome["gitt_finite_span_mAh"]) == span
         and Q(outcome["gitt_tolerance_mV"]) == reference, "registered data roster and model bounds")
    audits = {}
    for held in cells:
        fold = outcome["folds"][held]
        cal = [row for row in rows if row["cell"] != held]
        labels = list(dict.fromkeys(row["label_min"] for row in cal))
        need(len(labels) == 8 and labels == fold["training_labels"], "entire test cell withheld from curve fit")
        fit = fold["training_fit"]
        lo, hi = map(Q, fit["halfwidth_mV"])
        need(0 <= lo == hi, "attained exact training allowance")
        origin_edges = {edge: -span for edge in permutations(range(len(labels)), 2)}
        lower_proof(fit["lower_certificate"], lo, origin_edges, labels, cal, rate)
        edges = inequalities(cal, labels, hi, rate) | origin_edges
        check_graph(fit["upper_fit"], edges, cal, len(labels), hi, rate)
        vectors = [list(map(Q, row)) for row in fit["upper_fit"]["origin_potentials_mAh"]]
        canonical = [max(row[j] for row in vectors) for j in range(len(labels) + len(cal))]
        anchors = canonical[:len(labels)]
        need({label: Q(v) for label, v in fold["fixed_origins_mAh"].items()}
             == dict(zip(labels, anchors, strict=True)), "fixed canonical training origins")
        curves = {int(delay): [tuple(map(Q, pair)) for pair in points] for delay, points in fold["fixed_curves"].items()}
        need(set(curves) == set(old["delays_s"]), "both fixed delays")
        for delay, curve in curves.items():
            samples = [(q, r["voltage_mV"]) for q, r in zip(canonical[len(labels):], cal, strict=True)
                       if r["delay_s"] == delay]
            need([x for x, _ in curve] == sorted({x for x, _ in samples}) and len(curve) > 1
                 and all(0 <= v - w <= rate * (b - a) for (a, v), (b, w) in pairwise(curve)),
                 "fitted knots obey monotonicity and finite droop")
            for q, v in curve:
                floors = [m - hi if q <= x else m - hi - rate * (q - x) for x, m in samples]
                need(v == max(floors) and all(abs(v - y) <= hi for x, y in samples if x == q),
                     "frozen voltage knots derive only from the training measurements")
        common = (max(p[0][0] for p in curves.values()), min(p[-1][0] for p in curves.values()))
        need(list(common) == list(map(Q, fold["shared_charge_support_mAh"])) and common[0] < common[1],
             "same common interpolation interval")

        test = {}
        for row in rows:
            if row["cell"] != held:
                continue
            lo, hi = row["integrated_mAh"]
            a, b, v = test.setdefault(row["label_min"], (lo, hi, {}))
            need((a, b) == (lo, hi), "both delays share the measured current integral")
            v[row["delay_s"]] = row["voltage_mV"]
        predictions = fold["unconditioned_marginal_predictions"]
        need(len(test) == 4 and set(test) == set(predictions), "complete test discharges")
        support_counts, coverage = {"full": 0, "partial": 0, "outside": 0}, 0
        for label, (q_min, q_max, volts) in test.items():
            extent = (max(anchors) - span + q_min, min(anchors) + span + q_max)
            a, b = max(extent[0], common[0]), min(extent[1], common[1])
            status = "outside" if a > b else "full" if (a, b) == extent else "partial"
            pred = predictions[label]
            need(tuple(map(Q, pred["charge_extent_mAh"])) == extent and pred["support"] == status,
                 "voltage-independent current and origin support")
            bands, passes = {}, {}
            support_counts[status] += 1
            if a <= b:
                for delay, curve in curves.items():
                    low, high = evaluate(curve, b), evaluate(curve, a)
                    bands[str(delay)] = [low, high]
                    passes[str(delay)] = low <= volts[delay] <= high
            need(pred["supported_charge_mAh"] == (None if a > b else [str(a), str(b)])
                 and {d: list(map(Q, bound)) for d, bound in pred["voltage_bands_mV"].items()} == bands
                 and pred["marginal_readings_within_band"] == passes, "literal fixed-curve marginal predictions")
            coverage += sum(passes.values())

        result = fold["conditional_joint_fit"]
        support = jointly_possible(curves, common, test, anchors, span, None)
        at_reference = jointly_possible(curves, common, test, anchors, span, reference)
        need(fold["compatible_at_inherited_gitt_voltage_halfwidth"] is at_reference, "unchanged NMC reference check")
        maximum = Q(protocol["maximum_test_error_mV"])
        possible = jointly_possible(curves, common, test, anchors, span, maximum)
        status = "outside_joint_support" if not support else "feasible" if possible else "outside_voltage_budget"
        need(result["status"] == status, "joint support and voltage-budget classification")
        if status == "outside_voltage_budget":
            need(Q(result["excluded_halfwidth_mV"]) == maximum, "unchanged registered voltage budget")
        witnessed = 0
        if status == "feasible":
            low, high = map(Q, result["halfwidth_mV"])
            need(0 <= low <= high <= maximum and high - low <= Q(protocol["test_bracket_width_mV"])
                 and ((low == high == 0) or not jointly_possible(curves, common, test, anchors, span, low)),
                 "independently excluded lower fit allowance")
            witness = result["witness"]
            need(set(witness) == set(test), "one exact fit per held-out discharge")
            offsets = anchors.copy()
            for label, (a, b, observed) in test.items():
                o, q = (Q(witness[label][k]) for k in ("offset_mAh", "charge_mAh"))
                need(a <= q - o <= b and common[0] <= q <= common[1]
                     and all(abs(evaluate(curves[delay], q) - v) <= high for delay, v in observed.items()),
                     "test witness uses supported charge and both fixed voltages")
                offsets.append(o)
                witnessed += len(observed)
            need(max(offsets) - min(offsets) <= span, "combined training and test origins obey the inherited span")
        audits[held] = {"support": support_counts, "marginal_readings_within_band": coverage,
                        "compatible_at_inherited_gitt_voltage_halfwidth": at_reference,
                        "literal_test_witnesses": witnessed, "conditional_joint_status": status}
    return {"status": "PASS", "source_rows_reconstructed": count, "landmarks": len(rows), "folds": audits}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    *inputs, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    study = recorded(marker, args.study_sha256)
    report = audit(*inputs, study, args.freeze_sha256)
    print(encode(report | {"study_sha256": args.study_sha256}).decode(), end="")
