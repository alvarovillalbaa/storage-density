"""Read the current tape and independently exclude better joint fits."""

import argparse
from fractions import Fraction as Q
from itertools import combinations
from math import lcm

from run_joint import admit, bind, encode, need, recorded
from audit_pool import independent_charge


def interval_arcs(rows, files):
    previous = {i: (i, Q(0), Q(0)) for i in range(files)}
    result = []
    for node, (file, x0, x1, _, _) in enumerate(rows, files):
        source, lo, hi = previous[file]
        result.append((source, node, x0 - lo, x1 - hi))
        previous[file] = node, x0, x1
    return result


def stricter_exists(rows, files, width, rate, compare_span):
    # Encode a strict first-order perturbation in the low integer digits.
    # A simple cycle has at most size edges. The high digits therefore
    # dominate any nonzero sum at the original rational comparison point.
    size = files + len(rows)
    blocks = interval_arcs(rows, files)
    separation = []
    for (i, a), (j, b) in combinations(enumerate(rows, files), 2):
        gap = max(0, a[3] - b[4], b[3] - a[4])
        if gap:
            separation.append((i, j, gap / rate, Q(0) if compare_span else gap))
    step = Q(1) if compare_span else Q(0)
    denominator = lcm(width.denominator,
                      *(x.denominator for _, _, a, b in blocks + separation for x in (a, b)))
    tail = max([int(step * denominator)] + [int(b * denominator) for _, _, _, b in separation])
    factor = size * tail + 1

    def code(real, perturb=0):
        return int(real * denominator) * factor + int(perturb * denominator)

    base = [(i, j, code(hi)) for i, j, _, hi in blocks]
    base.extend((j, i, code(-lo)) for i, j, lo, _ in blocks)
    base.extend((i, j, code(width, -step)) for i in range(files) for j in range(files) if i != j)
    demands = [(i, j, code(a, b)) for i, j, a, b in separation]
    infinity = 2 * size * max(abs(w) for _, _, w in base) + 1
    d = [[0 if i == j else infinity for j in range(size)] for i in range(size)]
    for i, j, weight in base:
        d[i][j] = min(d[i][j], weight)
    for k in range(size):
        through = d[k]
        for row in d:
            first = row[k]
            for j, last in enumerate(through):
                if first + last < row[j]:
                    row[j] = first + last
    if any(d[i][i] < 0 for i in range(size)):
        return False, 1
    pending = [d]
    states = 0
    while pending:
        mat = pending.pop()
        states += 1
        places = [min(col) for col in zip(*mat)]
        candidates = []
        for i, j, g in demands:
            slack = g - abs(places[i] - places[j])
            if slack > 0:
                options = tuple((u, v) for u, v in ((i, j), (j, i)) if mat[v][u] >= g)
                if not options:
                    break
                candidates.append((2 - len(options), slack, options, g))
        else:
            if not candidates:
                return True, states
            _, _, options, g = max(candidates)
            for u, v in options:
                # Add the upper arc x_v <= x_u - g to an already-closed
                # matrix. A new simple path uses the new arc at most once.
                outgoing = mat[v]
                pending.append([
                    [min(cur, row[u] - g + next_cost) for cur, next_cost in zip(row, outgoing, strict=True)]
                    for row in mat
                ])
    return False, states


def verify_witness(rows, card, files, width, rate, exact_width):
    offsets = list(map(Q, card["offsets_mAh"]))
    points = list(map(Q, card["corrected_charges_mAh"]))
    mixtures = list(map(Q, card["block_mixtures"]))
    slopes = list(map(Q, card["slope_values_uV_per_sqrt_s"]))
    need(len(offsets) == files and min(offsets) == 0 and max(offsets) <= width, "offset span witness")
    if exact_width:
        need(max(offsets) == width, "attaining span")
    q = offsets + points
    for (i, j, lo, hi), fraction in zip(interval_arcs(rows, files), mixtures, strict=True):
        need(0 <= fraction <= 1 and q[j] - q[i] == lo + fraction * (hi - lo), "one coherent current integral")
    need(all(row[3] <= slope <= row[4] for row, slope in zip(rows, slopes, strict=True)),
         "directed band witnesses")
    need(all(abs(a - b) <= rate * abs(x - y)
         for (x, a), (y, b) in combinations(zip(points, slopes, strict=True), 2)),
         "one common slope curve")


def typed_rows(raw, charge, labels, family, policy, direction):
    result = []
    for r in raw:
        file = r["rest_label_minutes"]
        group = next(g for g in r["families"] if g["family"] == family)
        endpoints = group["projections"][int(policy == "without_rate_cap")]["endpoints"]
        values = [Q(e["point_V_per_sqrt_s"][0] if direction == "inner" else e["outer_slope_V_per_sqrt_s"])
                  * 1000000 for e in endpoints]
        q0, q1 = charge[r["pulse"]][file]
        result.append((labels.index(file), q0 * 1000, q1 * 1000, *values))
    return result


def check(plan, scope, pool_spec, upstream, pool, prior, inverse, study, pin):
    need(study["freeze_sha256"] == pin and study["study"] == plan["study"], "same joint study")
    charge = independent_charge(upstream["pulse"], pool_spec, pool["charge_at_pulse_start"], pool["samples_by_record"])
    rows = sorted([r for r in upstream["slope"]["rows"] if r["budget_V"] == scope["budget_V"]],
                  key=lambda r: (r["rest_label_minutes"], r["pulse"]))
    need(len(rows) == 39 and study["window_identities"] == prior["window_identities"] ==
         [[r["rest_label_minutes"], r["pulse"]] for r in rows], "same 39 GITT source windows")
    span_limit = Q(plan["absolute_offset_span_control_mAh"])
    labels = scope["labels_minutes"]
    files = len(labels)
    need(Q(study["half_step_span_mAh"]) == span_limit and set(study["models"]) == set(scope["policies"]),
         "same width and cap policies")
    probes = 0
    arms = 0
    classifications = 0
    for policy, cases in study["models"].items():
        need(set(cases) == set(scope["families"]), "all history families")
        for family, entry in cases.items():
            old = prior["models"][policy][family]
            old_span = old["multiples"]["1"]["models"]
            old_rate = inverse["models"][policy][family]
            reference = Q(old["reference_rate"])
            need(Q(entry["reference_rate"]) == reference and set(entry["directed"]) == {"inner", "outer"},
                 "both directed voltage bands and reference")
            rate_values = {}
            span_values = {}
            for role, card in entry["directed"].items():
                table = typed_rows(rows, charge, labels, family, policy, role)
                span, rate = (Q(card[tag]) for tag in ("minimum_offset_span_mAh", "minimum_half_step_rate"))
                verify_witness(table, card["span_witness"], files, span, reference, True)
                verify_witness(table, card["half_step_witness"], files, span_limit, rate, False)
                if span:
                    feasible, states = stricter_exists(table, files, span, reference, compare_span=True)
                    need(not feasible, "strictly smaller span excluded independently")
                    probes += states
                feasible, states = stricter_exists(table, files, span_limit, rate, compare_span=False)
                need(not feasible, "strictly smaller rate excluded independently")
                probes += states
                arms += 2
                need(Q(old_span["intersample_outer"]["span_mAh"]) <= span <= Q(old_span["trapezoid_" + role]["span_mAh"])
                     and Q(old_rate["intersample_outer"]["minimum_rate"]) <= rate <= Q(old_rate["trapezoid_" + role]["minimum_rate"])
                     and rate / reference == Q(card["half_step_rate_multiple"]), "earlier necessary and sufficient brackets")
                span_values[role] = span
                rate_values[role] = rate
            need(span_values["outer"] <= span_values["inner"] and rate_values["outer"] <= rate_values["inner"],
                 "valid directed bands")
            need(set(entry["half_step_decisions"]) == set(scope["slope_rate_multiples"]), "all fixed rate roles")
            for factor, decision in entry["half_step_decisions"].items():
                budget = reference * Q(factor)
                want = ("compatible" if rate_values["inner"] <= budget else
                        "excluded" if rate_values["outer"] > budget else "unresolved")
                need(decision == want, "exact half-step sensitivity classification")
                if factor == "1":
                    via_span = ("compatible" if span_values["inner"] <= span_limit else
                                "excluded" if span_values["outer"] > span_limit else "unresolved")
                    need(want == via_span, "direct and inverse reference agreement")
                classifications += 1
    return {"status": "PASS", "independent_current_rows": sum(pool["samples_by_record"].values()),
            "independent_charge_starts": sum(len(r) for r in charge.values()),
            "verified_exact_path_arms": arms, "strict_difference_matrix_states": probes,
            "verified_rate_classifications": classifications}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    plan, scope, pool_spec, upstream, pool, prior, inverse, freeze = bind()
    marker = admit(plan, freeze, args.freeze_sha256)
    study = recorded(marker, args.study_sha256)
    audit = check(plan, scope, pool_spec, upstream, pool, prior, inverse, study, args.freeze_sha256)
    print(encode(audit | {"study_sha256": args.study_sha256}).decode(), end="")
