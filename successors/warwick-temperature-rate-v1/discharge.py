"""Exact first-crossing charge, terminal energy, and transfer arithmetic."""

from fractions import Fraction as Q
from itertools import pairwise
from typing import NamedTuple


class Endpoint(NamedTuple):
    state: str
    charge: Q | None
    work: Q | None


def interval(a, b, f=Q(1)):
    t0, v0, i0 = a
    t1, v1, i1 = b
    h = (t1 - t0) * f / 3600
    di, dv = (i1 - i0) * f, (v1 - v0) * f
    return h * (i0 + di / 2), h * (i0 * v0 + (i0 * dv + v0 * di) / 2 + di * dv / 3)


def endpoints(points, levels):
    first = points[0][1]
    found = {v: Endpoint("initial_at_or_below", Q(0), Q(0)) for v in levels if first <= v}
    remaining = sorted(set(levels) - found.keys(), reverse=True)
    q, e = Q(0), Q(0)
    for left, right in pairwise(points):
        while remaining and right[1] <= remaining[0]:
            threshold = remaining.pop(0)
            f = (left[1] - threshold) / (left[1] - right[1])
            dq, de = interval(left, right, f)
            found[threshold] = Endpoint("crossed", q + dq, e + de)
        if not remaining:
            break
        dq, de = interval(left, right)
        q += dq
        e += de
    found.update((v, Endpoint("right_censored", None, None)) for v in remaining)
    return found


def forecast(corners):
    if any(x.work is None for x in corners):
        return {"status": "censored"}
    warmer, colder, target_warm, actual = corners
    if not warmer.work:
        return {"status": "zero_reference"}
    predicted = target_warm.work * colder.work / warmer.work
    error = predicted - actual.work
    result = {"status": "complete", "predicted_Wh": predicted, "error_Wh": error, "actual_Wh": actual.work}
    if all(x.charge for x in corners):
        means = [x.work / x.charge for x in corners]
        q = target_warm.charge * colder.charge / warmer.charge
        v = means[2] * means[1] / means[0]
        reach = (q - actual.charge) * (v + means[3]) / 2
        voltage = (v - means[3]) * (q + actual.charge) / 2
        if reach + voltage != error:
            raise ValueError("exact product allocation must close")
        result.update({"reach_Wh": reach, "voltage_Wh": voltage, "reach_dominates": abs(reach) > abs(voltage)})
    return result


def error_range(box):
    if None in box:
        return None
    (r0, r1), (c0, c1), (f0, f1), (t0, t1) = box
    if r0 == 0:
        return None
    return f0 * c0 / r1 - t1, f1 * c1 / r0 - t0
