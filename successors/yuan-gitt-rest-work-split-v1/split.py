"""Exact finite-rest reference integrals in the recorded charge coordinate."""

from bisect import bisect_right
from fractions import Fraction as Q
from itertools import pairwise
from typing import NamedTuple


class Curve(NamedTuple):
    depth: tuple
    integral: tuple
    voltage: tuple

    def at(self, depth):
        if not 0 <= depth <= self.depth[-1]:
            raise ValueError("finite-rest integral outside measured charge support")
        if depth == self.depth[-1]:
            return self.integral[-1]
        index = bisect_right(self.depth, depth) - 1
        return self.integral[index] + (depth - self.depth[index]) * self.voltage[index]


def from_pulses(widths, voltage):
    charge, work = [Q(0)], [Q(0)]
    for width, anchor in zip(widths, voltage, strict=True):
        if width <= 0:
            raise ValueError("reference needs positive pulse capacity")
        charge.append(charge[-1] + width)
        work.append(work[-1] + width * anchor)
    return Curve(tuple(charge), tuple(work), tuple(voltage))


def paired_gaps(ref):
    short, long_30, long_180 = (charge - discharge for charge, discharge in ref)
    return {
        "short_30": short,
        "long_30": long_30,
        "long_180": long_180,
        "long_180_minus_30": long_180 - long_30,
        "short_minus_long_common": short - long_30,
        "short_minus_long_native": short - long_180,
    }


def sign(value):
    return "positive" if value > 0 else "negative" if value < 0 else "equal"


def profile(points):
    values = [v / q for q, v in points[1:]]
    lengths = dict.fromkeys(("positive", "negative", "equal"), Q(0))
    for (left, a), (right, b) in pairwise(points):
        width = right - left
        if a * b < 0:
            before = width * abs(a) / abs(b - a)
            lengths[sign(a)] += before
            lengths[sign(b)] += width - before
        else:
            lengths[sign(a or b)] += width
    end = points[-1][0]
    if sum(lengths.values()) != end:
        raise ValueError("sign lengths partition common charge support")
    return {"mean_gap_range_mV": [min(values), max(values)], "full_depth_mV": values[-1],
            "sign_fractions": {key: value / end for key, value in lengths.items()}}


def decompose(depth, terminal_mWh, ref):
    reference_mWh = [value / 1000 for value in ref]
    residual_mWh = [actual - reference for actual, reference in zip(terminal_mWh, reference_mWh, strict=True)]

    def mean(parts):
        charge, discharge = parts
        return (charge - discharge) * 1000 / depth

    return {
        "branch_terminal_mWh": terminal_mWh, "branch_reference_mWh": reference_mWh,
        "branch_residual_mWh": residual_mWh, "terminal_gap_mV": mean(terminal_mWh),
        "rest_reference_gap_mV": mean(reference_mWh), "residual_gap_mV": mean(residual_mWh),
    }
