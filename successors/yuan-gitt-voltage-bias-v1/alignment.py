"""Exact common alignment of piecewise-linear rest-voltage data."""

from fractions import Fraction as Q
from itertools import combinations, pairwise

from compare import affine_minimum, interpolate


def free_bias_minimum(left, right):
    """Return the smallest half-range and an attaining unit coordinate."""
    slopes = [b - a for a, b in zip(left, right, strict=True)]
    times = {Q(0), Q(1)}
    for (a, m), (b, n) in combinations(zip(left, slopes, strict=True), 2):
        if m != n:
            t = (b - a) / (m - n)
            if 0 < t < 1:
                times.add(t)

    def half_range(t):
        values = [a + t * m for a, m in zip(left, slopes, strict=True)]
        return (max(values) - min(values)) / 2, t

    return min(map(half_range, times))


def discrepancies(branches, shift):
    return [
        (direction, row["pulse_step"], row["v30_mV"] -
         interpolate(long, row["q_mAh"] + sign * shift, "v30_mV"))
        for direction, sign, short, long in branches for row in short
    ]


def fit(branches, radius, free_bias):
    changes = {
        sign * (knot["q_mAh"] - row["q_mAh"])
        for _, sign, short, long in branches for row in short for knot in long
        if abs(knot["q_mAh"] - row["q_mAh"]) < radius
    }
    positions = sorted(changes | {-radius, radius})
    values = [[v for _, _, v in discrepancies(branches, p)] for p in positions]
    solve = free_bias_minimum if free_bias else affine_minimum
    candidates = []
    for (lo, hi), (left, right) in zip(pairwise(positions), pairwise(values), strict=True):
        error, t = solve(left, right)
        candidates.append((error, lo + (hi - lo) * t))
    error, shift = min(candidates)
    rows = discrepancies(branches, shift)
    low = min(v for _, _, v in rows)
    high = max(v for _, _, v in rows)
    bias = (high + low) / 2 if free_bias else Q(0)

    return {
        "maximum_error_mV": error,
        "charge_radius_mAh": radius,
        "charge_shift_mAh": shift,
        "voltage_bias_mV": bias,
        "knots": len(rows),
        "intervals": len(positions) - 1,
        "lowest_residual": observation(rows, low),
        "highest_residual": observation(rows, high),
    }


def observation(rows, value):
    direction, step, residual = next(record for record in rows if record[2] == value)
    return {"direction": direction, "pulse_step": step, "raw_residual_mV": residual}
