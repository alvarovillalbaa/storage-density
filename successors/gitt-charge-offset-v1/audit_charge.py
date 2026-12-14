"""Verify raw charge, witness slopes, and strict offset-span exclusions."""

import argparse
from fractions import Fraction as Q
from itertools import combinations

from run_charge import admit, bind, encode, need, recorded
from audit_pool import independent_charge


def below_width(pair_exclusions, n, width):
    # Upper difference bounds over rational + infinitesimal arithmetic.
    # The second coordinate is the coefficient of a positive infinitesimal.
    # A strict global width uses coefficient -1 on every off-diagonal arc.
    base = [[(Q(0), 0) if i == j else (width, -1) for j in range(n)] for i in range(n)]
    queue = [base]
    probes = 0
    while queue:
        mat = queue.pop()
        probes += 1
        for k in range(n):
            for i in range(n):
                a, b = mat[i][k]
                for j in range(n):
                    c, d = mat[k][j]
                    mat[i][j] = min(mat[i][j], (a + c, b + d))
        if any(mat[i][i] < (0, 0) for i in range(n)):
            continue
        x = [min(row[j] for row in mat) for j in range(n)]
        for i, j, low, high in reversed(pair_exclusions):
            distance = (x[j][0] - x[i][0], x[j][1] - x[i][1])
            if (low, 0) < distance < (high, 0):
                first = [row.copy() for row in mat]
                first[i][j] = min(mat[i][j], (low, 0))
                mat[j][i] = min(mat[j][i], (-high, 0))
                queue.extend((first, mat))
                break
        else:
            return True, probes
    return False, probes


def absolute_rate(rows):
    bound = Q(0)
    for (_, _, x0, x1, lo, _), (_, _, y0, y1, _, hi) in ((a, b) for a in rows for b in rows):
        if lo > hi:
            difference = abs(x0 + x1 - y0 - y1) / 2
            if not difference:
                return None
            bound = max(bound, (lo - hi) / difference)
    return bound


def exclusions(rows, rate, uncertain):
    answer = []
    for a, b in combinations(rows, 2):
        i, _, x0, x1, lo0, hi0 = a
        j, _, y0, y1, lo1, hi1 = b
        demand = max(lo0 - hi1, lo1 - hi0, Q(0))
        if not demand:
            continue
        # Necessary separation gives a forced-conflict interval only if
        # both extrema of the charge-difference interval miss the target.
        if uncertain and i != j:
            lo, hi = y0 - x1, y1 - x0
        elif uncertain:
            lo, hi = y0 - x0, y1 - x1
        else:
            lo = hi = (y0 + y1 - x0 - x1) / 2
        left, right = -demand / rate - lo, demand / rate - hi
        if i == j:
            need(not left < 0 < right, "same-file requirement satisfied")
        elif left < right:
            answer.append((i, j, left, right))
    return answer


def check_model(record, rows, rate, uncertain, n):
    x = list(map(Q, record["initial_offsets_mAh"]))
    span = Q(record["span_mAh"])
    need(len(x) == n and min(x) == 0 and max(x) == span, "exact normalized offset witness")
    cuts = exclusions(rows, rate, uncertain)
    need(all(not a < x[j] - x[i] < b for i, j, a, b in cuts), "no forced pair conflict")
    if not uncertain:
        slopes = list(map(Q, record["voltage_slopes_uV_per_sqrt_s"]))
        need(all(lo <= v <= hi for (_, _, _, _, lo, hi), v in zip(rows, slopes, strict=True)),
             "within directed slope bands")
        points = [((lo + hi) / 2 + x[i], v) for (i, _, lo, hi, _, _), v in zip(rows, slopes, strict=True)]
        need(all(abs(a - b) <= rate * abs(u - v) for (u, a), (v, b) in combinations(points, 2)),
             "one Lipschitz slope witness")
    smaller, probes = below_width(cuts, n, span) if span else (False, 0)
    need(not smaller, "strictly smaller offset span excluded")
    return span, probes


def audit(plan, old_plan, upstream, previous, report, pin):
    need(report["study"] == plan["study"] and report["freeze_sha256"] == pin, "pinned study identity")
    charge = independent_charge(upstream["pulse"], old_plan, previous["charge_at_pulse_start"],
                                previous["samples_by_record"])
    rows = sorted((r for r in upstream["slope"]["rows"] if r["budget_V"] == plan["budget_V"]),
                  key=lambda r: (r["rest_label_minutes"], r["pulse"]))
    need(len(rows) == 39 and report["window_identities"] == [[r["rest_label_minutes"], r["pulse"]] for r in rows],
         "registered window identities")
    labels = plan["labels_minutes"]
    n = len(labels)
    audits = 0
    probes = 0
    exact_arms = ("intersample_outer", "trapezoid_outer", "trapezoid_inner")
    need(set(report["models"]) == set(plan["policies"]), "all cap policies")
    for cap, families in report["models"].items():
        need(set(families) == set(plan["families"]), "all history families")
        for family, card in families.items():
            bands = {"inner": [], "outer": []}
            for r in rows:
                label, pulse = r["rest_label_minutes"], r["pulse"]
                a, b = (v * 1000 for v in charge[pulse][label])
                arm = next(part for part in r["families"] if part["family"] == family)
                low, high = arm["projections"][0 if cap == "local_rate_cap" else 1]["endpoints"]
                for key in bands:
                    values = [Q(end["point_V_per_sqrt_s"][0] if key == "inner" else end["outer_slope_V_per_sqrt_s"])
                              * 1000000 for end in (low, high)]
                    bands[key].append((labels.index(label), pulse, a, b, *values))
            for key, interval_rows in bands.items():
                expected_zero = absolute_rate(interval_rows)
                observed_zero = card["zero_offset_rate"][key]
                need(observed_zero == (None if expected_zero is None else str(expected_zero)), "zero offset rate")
                expected = [absolute_rate([r for r in interval_rows if r[0] == i]) for i in range(n)]
                need(card["within_file_rates"][key] == list(map(str, expected)), "independent reference roughness")
                if key == "inner":
                    need(Q(card["reference_rate"]) == max(expected), "largest exact inner rate")
            need(set(card["multiples"]) == set(plan["slope_rate_multiples"]), "all rate multipliers")
            for factor, result in card["multiples"].items():
                rate = Q(card["reference_rate"]) * Q(factor)
                need(rate == Q(result["rate_limit"]) and set(result["models"]) == set(exact_arms),
                     "registered charge and slope arms")
                spans = {}
                for role, record in result["models"].items():
                    spans[role], examined = check_model(record, bands[role.split("_")[1]], rate,
                                                        role == "intersample_outer", n)
                    probes += examined
                    audits += 1
                bound = Q(plan["threshold_span_mAh"])
                outer, inner = spans["trapezoid_outer"], spans["trapezoid_inner"]
                need(spans["intersample_outer"] <= outer <= inner, "nested voltage and charge models")
                for label, lower in (("trapezoid", outer), ("intersample", spans["intersample_outer"])):
                    expected = "compatible" if inner <= bound else "excluded" if lower > bound else "unresolved"
                    need(result["half_step_decision"][label] == expected, "exact half-step classification")
    return {"status": "PASS", "independent_raw_rows": sum(previous["samples_by_record"].values()),
            "independent_charge_starts": sum(len(r) for r in charge.values()),
            "exact_span_models": audits, "independent_strict_difference_bound_probes": probes}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    plan, old_plan, upstream, previous, metadata = bind()
    marker = admit(plan, metadata, args.freeze_sha256)
    report = recorded(marker, args.study_sha256)
    result = audit(plan, old_plan, upstream, previous, report, args.freeze_sha256)
    print(encode(result | {"study_sha256": args.study_sha256}).decode(), end="")
