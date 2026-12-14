"""Median interaction transfer and exact paired cutoff-offset bounds."""

from fractions import Fraction
from statistics import median
from typing import NamedTuple


class Cell(NamedTuple):
    model: str
    label: str
    rated_ah: Fraction
    additive: Fraction
    measured: Fraction
    additive_range: tuple[Fraction, Fraction]
    measured_range: tuple[Fraction, Fraction]

    def interaction(self):
        low, high = self.additive_range
        start, end = self.measured_range
        return ((self.measured - self.additive) / self.rated_ah,
                (start - high) / self.rated_ah, (end - low) / self.rated_ah)


def correction(rated_ah, donors):
    nominal, lower, upper = (
        rated_ah * median(column)
        for column in zip(*(d.interaction() for d in donors), strict=True)
    )
    return nominal, (lower, upper)


def donor_groups(target, cells):
    return {
        "same_model": [d for d in cells if d.model == target.model and d.label != target.label],
        "other_models": [d for d in cells if d.model != target.model],
    }


def paired_contrast(a, c, target):
    return abs(max(0, a + c) - target) - abs(max(0, a) - target)


def contrast_bounds(additive, adjustment, actual):
    """Exact extrema over an independent box of additive, correction and target energy."""
    amin, amax = additive
    cmin, cmax = adjustment
    values = []
    for target in actual:
        for c in adjustment:
            # With the correction fixed, the affine pieces change at clipping
            # thresholds and at zero absolute error for either prediction.
            for a in (amin, amax, 0, -c, target, target - c):
                if amin <= a <= amax:
                    values.append(paired_contrast(a, c, target))
        # With the additive estimate fixed, the only interior minimum in
        # correction is where the corrected prediction reaches the target.
        lo = max(amin, target - cmax)
        hi = min(amax, target - cmin)
        if lo <= hi:
            values.extend(paired_contrast(a, target - a, target) for a in (lo, hi))
    return min(values), max(values)


def verdict(bounds):
    low, high = bounds
    if high < 0:
        return "strictly_better"
    if low > 0:
        return "strictly_worse"
    if low == high == 0:
        return "always_tied"
    return "unresolved"
