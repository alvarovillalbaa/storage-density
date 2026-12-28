"""Verify exact half-step witnesses and independently exclude lower rates."""

import argparse
from fractions import Fraction as Q
from itertools import combinations
from math import lcm

from run_inverse import admit, bind, encode, need, recorded, samples
from audit_charge import below_width


def requirements(rows, wide):
    for a, b in combinations(rows, 2):
        i, x, upper_x, lo0, hi0 = a
        j, y, upper_y, lo1, hi1 = b
        gap = max(0, lo1 - hi0, lo0 - hi1)
        if gap:
            if not wide:
                lo = hi = (y + upper_y - x - upper_x) / 2
            elif i == j:
                lo, hi = y - x, upper_y - upper_x
            else:
                lo, hi = y - upper_x, upper_y - x
            yield i, j, lo, hi, gap


def prove_maximum(pairs, n, width, s):
    denominator = lcm(width.denominator, *(v.denominator for _, _, lo, hi, g in pairs for v in (g * s - hi, g * s + lo)))
    sensitivity = max(g for _, _, _, _, g in pairs)
    larger = s + 1 / (2 * denominator * n * sensitivity)
    forbidden = []
    for i, j, lo, hi, g in pairs:
        left, right = -g * larger - lo, g * larger - hi
        if i == j and left < 0 < right:
            return 0
        if i != j and left < right:
            forbidden.append((i, j, left, right))
    scale = lcm(width.denominator, *(v.denominator for _, _, lo, hi in forbidden for v in (lo, hi)))
    widened = width + Q(1, 2 * scale * n)
    feasible, probes = below_width(forbidden, n, widened)
    need(not feasible, "larger reciprocal excluded including span equality")
    return probes


def check_arm(rows, result, n, width, wide):
    s = Q(result["reciprocal"])
    rate = Q(result["minimum_rate"])
    need(rate > 0 and s * rate == 1, "exact reciprocal rate identity")
    x = list(map(Q, result["offsets_mAh"]))
    need(len(x) == n and min(x) == 0 <= max(x) <= width, "attaining offset span")
    pairs = list(requirements(rows, wide))
    for i, j, lo, hi, g in pairs:
        diff = x[j] - x[i]
        need(max(diff + hi, -diff - lo) >= g * s, "all pair separations")
    if not wide:
        slopes = list(map(Q, result["voltage_slopes_uV_per_sqrt_s"]))
        positions = []
        for (i, lo, hi, s0, s1), v in zip(rows, slopes, strict=True):
            need(s0 <= v <= s1, "fixed-charge slope witness in band")
            positions.append((x[i] + (lo + hi) / 2, v))
        need(all(abs(a - b) <= rate * abs(x - y) for (x, a), (y, b) in combinations(positions, 2)),
             "attaining Lipschitz curve")
    return rate, prove_maximum(pairs, n, width, s)


def check(plan, scope, upstream, pool, previous, saved, pin):
    rows, charges = samples(scope, upstream, pool)
    size = len(scope["labels_minutes"])
    width = Q(scope["threshold_span_mAh"])
    need(saved["study"] == plan["study"] and saved["freeze_sha256"] == pin and Q(saved["maximum_offset_span_mAh"]) == width,
         "registered role and half-step")
    need(set(saved["models"]) == set(previous["models"]), "all rate-cap policies")
    probes, arms_checked, controls = 0, 0, 0
    for policy, families in saved["models"].items():
        need(set(families) == set(scope["families"]), "all nuisance families")
        for family, arms in families.items():
            old = previous["models"][policy][family]
            need(set(arms) == {"intersample_outer", "trapezoid_outer", "trapezoid_inner"}, "all three fixed-width arms")
            rated = {}
            for role, card in arms.items():
                table = []
                outer = role.endswith("_outer")
                for r in rows:
                    label = r["rest_label_minutes"]
                    f = scope["labels_minutes"].index(label)
                    q = [1000 * Q(x) for x in charges[r["pulse"]][str(label)]]
                    nuisance = next(item for item in r["families"] if item["family"] == family)
                    endpoints = nuisance["projections"][int(policy == "without_rate_cap")]["endpoints"]
                    slopes = [1000000 * Q(item["outer_slope_V_per_sqrt_s"] if outer else item["point_V_per_sqrt_s"][0])
                              for item in endpoints]
                    table.append((f, *q, *slopes))
                minimum, count = check_arm(table, card, size, width, role == "intersample_outer")
                probes += count
                rated[role] = minimum
                arms_checked += 1
                need(Q(card["reference_multiple"]) == minimum / Q(old["reference_rate"]), "exact normalized rate")
                for point in old["multiples"].values():
                    need((minimum <= Q(point["rate_limit"])) ==
                         (Q(point["models"][role]["span_mAh"]) <= width), "prior inverse rate decisions")
                    controls += 1
            need(rated["intersample_outer"] <= rated["trapezoid_outer"] <= rated["trapezoid_inner"],
                 "nested current and slope models")
    return {"status": "PASS", "exact_rate_arms": arms_checked, "parent_rate_limit_controls": controls,
            "strict_difference_bound_probes": probes}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    plan, scope, _, upstream, pool, previous, meta = bind()
    marker = admit(plan, meta, args.freeze_sha256)
    stored = recorded(marker, args.study_sha256)
    audit = check(plan, scope, upstream, pool, previous, stored, args.freeze_sha256)
    print(encode(audit | {"study_sha256": args.study_sha256}).decode(), end="")
