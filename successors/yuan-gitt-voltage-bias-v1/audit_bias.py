"""Verify attaining offsets and exclude every strictly better fit."""

import argparse
from fractions import Fraction as Q
from itertools import combinations, pairwise
from pathlib import PurePosixPath

from run_bias import admit, bind, encode, need, recorded


def branch_rows(entry, direction, sign):
    short = entry["short"]["curves"][direction]
    long = entry["long"]["curves"][direction]
    curve = [(Q(row["q_mAh"]), Q(row["v30_mV"])) for row in long]
    parent = entry["comparisons"][direction]["common_translation"]
    steps = {item["pulse_step"] for item in parent["points"]}
    radius = min(Q(short[0]["q_mAh"]), curve[0][0])
    rows = [(direction, r["pulse_step"], Q(r["q_mAh"]), Q(r["v30_mV"]), sign, curve)
            for r in short if curve[0][0] + radius <= Q(r["q_mAh"]) <= curve[-1][0] - radius]
    need({row[1] for row in rows} == steps and len(rows) == len(steps) and radius == Q(parent["radius_mAh"]),
         "fixed cohort and source-supported radius")
    return rows, radius


def residual(row, shift):
    _, _, q, voltage, direction, curve = row
    query = q + direction * shift
    for (x, u), (y, v) in pairwise(curve):
        if x <= query <= y:
            return voltage - ((y - query) * u + (query - x) * v) / (y - x)
    raise ValueError("uncovered query in audit")


def can_improve(left, right, limit, free):
    """Decide intersection of strict linear inequalities over the closed unit interval."""
    if not limit:
        return False
    if free:
        ends = ((left[i] - left[j], right[i] - right[j])
                for i, j in combinations(range(len(left)), 2))
        limit *= 2
    else:
        ends = zip(left, right, strict=True)
    lower, upper = None, None
    for start, stop in ends:
        for a, b in ((start, stop), (-start, -stop)):
            if a == b:
                if a >= limit:
                    return False
            elif a < b:
                cut = (limit - a) / (b - a)
                upper = cut if upper is None else min(upper, cut)
            else:
                cut = (limit - a) / (b - a)
                lower = cut if lower is None else max(lower, cut)
        if (lower is not None and lower >= 1) or (upper is not None and upper <= 0):
            return False
        if lower is not None and upper is not None and lower >= upper:
            return False
    return True


def prove(rows, radius, claim, free):
    shift, bias, error = (Q(claim[k]) for k in ("charge_shift_mAh", "voltage_bias_mV", "maximum_error_mV"))
    need(abs(shift) <= radius == Q(claim["charge_radius_mAh"]) and len(rows) == claim["knots"],
         "admitted shift and complete knot count")
    observed = {(row[0], row[1]): residual(row, shift) for row in rows}
    lo, hi = min(observed.values()), max(observed.values())
    need(bias == ((hi + lo) / 2 if free else 0) and max(hi - bias, bias - lo) == error,
         "exact attained error and bias")
    for key, expected in (("lowest_residual", lo), ("highest_residual", hi)):
        item = claim[key]
        need(observed[(item["direction"], item["pulse_step"])] == Q(item["raw_residual_mV"]) == expected,
             "active archived observation")
    breaks = {-radius, radius}
    for _, _, q, _, sign, curve in rows:
        for x, _ in curve:
            pos = (x - q) / sign
            if -radius < pos < radius:
                breaks.add(pos)
    endpoints = [[residual(row, s) for row in rows] for s in sorted(breaks)]
    need(len(endpoints) - 1 == claim["intervals"], "all charge-knot intervals")
    need(all(not can_improve(a, b, error, free) for a, b in pairwise(endpoints)),
         "strict improvement impossible on every interval")
    return len(endpoints) - 1


def audit(plan, earlier, result, freeze_pin):
    need(result["study"] == plan["study"] and result["freeze_sha256"] == freeze_pin
         and result["band_mV"] == plan["comparison_band_mV"]
         and result["pairs"].keys() == earlier["pairs"].keys(), "complete pinned offsets result")
    intervals, knots, arms = 0, 0, 0
    for label, entry in earlier["pairs"].items():
        charge, rc = branch_rows(entry, "charge", 1)
        discharge, rd = branch_rows(entry, "discharge", -1)
        joint = charge + discharge
        values = result["pairs"][label]
        need(values["type"] == PurePosixPath(entry["short"]["member"]).stem.split("_")[-1], "cell type")
        common = values["joint_charge_free_bias"]
        zero = values["joint_charge_zero_bias"]
        separate = values["separate_charge_free_bias"]
        for rows, radius, claim, free in (
            (charge, rc, separate["charge"], True), (discharge, rd, separate["discharge"], True),
            (joint, min(rc, rd), common, True), (joint, min(rc, rd), zero, False),
        ):
            intervals += prove(rows, radius, claim, free)
            arms += 1
        split = max(Q(s["maximum_error_mV"]) for s in separate.values())
        need(split <= Q(common["maximum_error_mV"]) <= Q(zero["maximum_error_mV"]), "nested fit families")
        knots += len(joint)
    need(knots == 168 and arms == 20, "complete paired fit roster")
    return {"status": "PASS", "fit_minima_checked": arms, "charge_intervals_checked": intervals,
            "fixed_short_run_knots_checked": knots}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--study-sha256", required=True)
    args = parser.parse_args()
    plan, earlier, marker = bind()
    result = recorded(admit(marker, args.freeze_sha256), args.study_sha256)
    checked = audit(plan, earlier, result, args.freeze_sha256)
    print(encode(checked | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
