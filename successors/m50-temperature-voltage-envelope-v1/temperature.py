"""Exact Chebyshev envelopes for one constant temperature coefficient."""

from fractions import Fraction as Q
from itertools import combinations
from typing import NamedTuple

from envelope import deviations


COVARIATES = ("cell_temperature", "cell_over_chamber")
FITS = ("free", "bounded")


class Line(NamedTuple):
    slope: Q
    intercept: Q


def constraints(points, rates):
    pairs = tuple(combinations(range(len(rates)), 2))
    triples = tuple(combinations(range(len(rates)), 3))
    retained = {name: {Q(0): Q(0)} for name in COVARIATES}
    for _, voltage, cell, chamber in points:
        intercepts = deviations(voltage, rates, pairs, triples)
        rise = tuple(t - c for t, c in zip(cell, chamber, strict=True))
        for name, values in zip(COVARIATES, (cell, rise), strict=True):
            lines = retained[name]
            for bias, slope in zip(intercepts, deviations(values, rates, pairs, triples), strict=True):
                b, m = bias / 2, -slope / 2
                old = lines.get(m)
                if old is None or b > old:
                    lines[m] = b
    return retained


def union(constraint_sets):
    joined = {Q(0): Q(0)}
    for lines in constraint_sets:
        for m, b in lines.items():
            old = joined.get(m)
            if old is None or b > old:
                joined[m] = b
    return joined


def upper_hull(lines):
    hull = []
    for m, b in sorted(lines.items()):
        start = None
        while hull:
            previous, left = hull[-1]
            start = (previous.intercept - b) / (m - previous.slope)
            if left is None or start > left:
                break
            hull.pop()
        hull.append((Line(m, b), start))
    return hull


def best_coefficients(hull):
    i = next((j for j, (line, _) in enumerate(hull) if line.slope >= 0), None)
    if i is None:
        raise ValueError("the nonnegative residual constraint always gives a bounded minimum")
    line, lo = hull[i]
    if line.slope > 0:
        return lo, lo
    hi = hull[i + 1][1] if i + 1 < len(hull) else None
    return lo, hi


def fit(lines, box, target):
    hull = upper_hull(lines)
    left, right = best_coefficients(hull)
    free = max(left, Q(0)) if left is not None else Q(0)
    if right is not None:
        free = min(free, right)
    bounded = max(-box, min(box, free))
    baseline = max(line.intercept for line, _ in hull)
    models = {"zero_coefficient_error_V": baseline}
    for name, beta in zip(FITS, (free, bounded), strict=True):
        residual = max(line.intercept + line.slope * beta for line, _ in hull)
        models[name] = {"residual_V": residual, "beta_V_per_K": beta, "meets_target": residual <= target}
    return models
