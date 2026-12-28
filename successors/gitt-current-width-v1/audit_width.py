"""Verify current mixtures and independently exclude smaller radii."""

import argparse
from fractions import Fraction as Q
from itertools import combinations, permutations
from math import lcm

from run_width import admit, bind, encode, need, recorded
from audit_joint import interval_arcs, typed_rows, verify_witness
from audit_pool import independent_charge


def feasible(rows, files, width, rate, fraction, strict):
    """Check the stated fraction, optionally infinitesimally to its left."""
    size = files + len(rows)
    upper = [(i, j, width, Q(0)) for i, j in permutations(range(files), 2)]
    for i, j, lo, hi in interval_arcs(rows, files):
        midpoint, radius = (lo + hi) / 2, (hi - lo) / 2
        perturb = -radius if strict else Q(0)
        upper.extend(((i, j, midpoint + fraction * radius, perturb),
                      (j, i, -midpoint + fraction * radius, perturb)))
    separations = []
    for (i, a), (j, b) in combinations(enumerate(rows, files), 2):
        gap = max(a[3] - b[4], b[3] - a[4], Q(0))
        if gap:
            separations.append((i, j, gap / rate))
    denominator = lcm(*(x.denominator for _, _, a, b in upper for x in (a, b)),
                      *(g.denominator for _, _, g in separations))
    # The low digits encode the one-sided slope. Any simple cycle's
    # leading digits dominate its total perturbation if they are nonzero.
    factor = size * max(abs(int(gradient * denominator)) for _, _, _, gradient in upper) + 1
    base = [(i, j, int(weight * denominator) * factor + int(gradient * denominator))
            for i, j, weight, gradient in upper]
    demands = [(i, j, int(gap * denominator) * factor) for i, j, gap in separations]
    infinity = size * (sum(abs(w) for _, _, w in base) + sum(g for _, _, g in demands)) + 1
    matrix = [[0 if i == j else infinity for j in range(size)] for i in range(size)]
    for i, j, weight in base:
        matrix[i][j] = min(matrix[i][j], weight)
    for k in range(size):
        via = matrix[k]
        for row in matrix:
            first = row[k]
            for j, last in enumerate(via):
                row[j] = min(row[j], first + last)
    if any(matrix[i][i] < 0 for i in range(size)):
        return False, 1

    pending = [matrix]
    checked = 0
    while pending:
        table = pending.pop()
        checked += 1
        witness = [min(col) for col in zip(*table)]
        choices = []
        for i, j, distance in demands:
            deficit = distance - abs(witness[j] - witness[i])
            if deficit <= 0:
                continue
            allowed = [(u, v) for u, v in ((i, j), (j, i)) if table[v][u] >= distance]
            if not allowed:
                break
            choices.append((2 - len(allowed), deficit, distance, allowed))
        else:
            if not choices:
                return True, checked
            _, _, distance, allowed = max(choices)
            for u, v in allowed:
                outgoing = table[v]
                pending.append([[min(old, row[u] - distance + dest) for old, dest in zip(row, outgoing, strict=True)]
                                for row in table])
    return False, checked


def verify_case(rows, card, files, span, rate):
    reported = card["minimum_radius_fraction"]
    witness = card["witness"]
    if reported is None:
        possible, states = feasible(rows, files, span, rate, Q(1), False)
        need(witness is None and not possible, "full-width exclusion")
        return None, states
    fraction = Q(reported)
    need(0 <= fraction <= 1, "radius fraction in its registered domain")
    verify_witness(rows, witness, files, span, rate, False)
    nodes = list(map(Q, witness["offsets_mAh"] + witness["corrected_charges_mAh"]))
    for i, j, lo, hi in interval_arcs(rows, files):
        need(abs(2 * (nodes[j] - nodes[i]) - lo - hi) <= fraction * (hi - lo),
             "integral within the claimed radius")
    if fraction == 0:
        return fraction, 0
    possible, states = feasible(rows, files, span, rate, fraction, True)
    need(not possible, "strictly smaller radius excluded")
    return fraction, states


def check(plan, scope, pool_spec, upstream, pool, prior, inverse, previous, study, pin):
    need(study["study"] == plan["study"] and study["freeze_sha256"] == pin, "matching frozen study")
    charges = independent_charge(upstream["pulse"], pool_spec, pool["charge_at_pulse_start"],
                                 pool["samples_by_record"])
    raw = sorted((r for r in upstream["slope"]["rows"] if r["budget_V"] == scope["budget_V"]),
                 key=lambda r: (r["rest_label_minutes"], r["pulse"]))
    need(len(raw) == 39 and study["window_identities"] == previous["window_identities"] ==
         [[r["rest_label_minutes"], r["pulse"]] for r in raw], "all 39 pulse windows")
    policies, families, labels = scope["policies"], scope["families"], scope["labels_minutes"]
    design = plan["offset_spans_and_rate_multiples"]
    need(set(study["models"]) == set(policies), "all cap policies")
    totals = {"feasible_directed_minima": 0, "excluded_directed_fits": 0, "strict_positive_minima": 0,
              "matrix_states": 0, "joint_endpoint_checks": 0, "trapezoidal_endpoint_checks": 0}
    for policy, group in study["models"].items():
        need(set(group) == set(families), "all history families")
        for family, card in group.items():
            old = prior["models"][policy][family]
            predecessor = previous["models"][policy][family]
            reference = Q(old["reference_rate"])
            need(Q(card["reference_rate"]) == reference and set(card["spans"]) == set(design),
                 "registered spans and within-file reference")
            bands = {r: typed_rows(raw, charges, labels, family, policy, r) for r in ("inner", "outer")}
            for span_key, factors in card["spans"].items():
                span = Q(span_key)
                need(set(factors) == set(design[span_key]), "registered slope limits")
                last = {"inner": Q(2), "outer": Q(2)}
                for multiple in sorted(factors, key=Q):
                    result = factors[multiple]
                    rate = reference * Q(multiple)
                    need(Q(result["slope_rate_limit"]) == rate and set(result["directed"]) == set(bands),
                         "correct rate and both voltage projections")
                    extrema = {}
                    for role, observations in bands.items():
                        value, states = verify_case(observations, result["directed"][role], len(labels), span, rate)
                        totals["matrix_states"] += states
                        totals["feasible_directed_minima"] += int(value is not None)
                        totals["excluded_directed_fits"] += int(value is None)
                        totals["strict_positive_minima"] += int(value is not None and value > 0)
                        numeric = Q(2) if value is None else value
                        need(numeric <= last[role], "extra slope flexibility cannot raise the minimum")
                        last[role] = extrema[role] = numeric
                        anchor = predecessor["directed"][role]
                        if span == 0:
                            trapezoid = old["zero_offset_rate"][role]
                            full = Q(anchor["minimum_offset_span_mAh"]) == 0
                        else:
                            trapezoid = inverse["models"][policy][family]["trapezoid_" + role]["minimum_rate"]
                            full = Q(anchor["minimum_half_step_rate"]) <= rate
                        linear = trapezoid is not None and Q(trapezoid) <= rate
                        need((value == 0) == linear and (value is not None) == full, "endpoint parity")
                        totals["joint_endpoint_checks"] += 1
                        totals["trapezoidal_endpoint_checks"] += 1
                    need(extrema["outer"] <= extrema["inner"], "nested voltage projections")
                    status = ("compatible" if extrema["inner"] <= 1 else "unresolved"
                              if extrema["outer"] <= 1 else "excluded_at_full_width")
                    need(result["classification"] == status, "direction-aware classification")
    return totals | {"status": "PASS", "independent_current_samples": sum(pool["samples_by_record"].values()),
                     "independent_pulse_start_charge_intervals": sum(len(v) for v in charges.values())}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    plan, scope, pool_spec, upstream, pool, prior, inverse, previous, freeze = bind()
    marker = admit(freeze, args.freeze_sha256)
    study = recorded(marker, args.study_sha256)
    audit = check(plan, scope, pool_spec, upstream, pool, prior, inverse, previous, study, args.freeze_sha256)
    print(encode(audit | {"study_sha256": args.study_sha256}).decode(), end="")
