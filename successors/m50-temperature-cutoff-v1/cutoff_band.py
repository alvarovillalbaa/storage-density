"""Continuous cutoff partitions and exact stop-charge and work comparisons."""

from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise
from math import isqrt
from typing import NamedTuple

ARMS = ("zero", "donor")


class Contact(NamedTuple):
    charge: tuple
    work: tuple


def value(line, x):
    return line[0] + line[1] * x


class FirstPassage:
    def __init__(self, profile):
        self.levels = [-profile.volts[0]]
        self.segments = []
        work = Q(0)
        for lo, hi, v0, v1 in profile.intervals():
            if -v1 > self.levels[-1]:
                b = (hi - lo) / (v1 - v0)
                self.segments.append(Contact((lo - b * v0, b), (work - b * v0**2 / 2, b / 2)))
                self.levels.append(-v1)
            work += (hi - lo) * (v0 + v1) / 2

    def contact(self, cutoff):
        i = bisect_left(self.levels, -cutoff)
        if i == len(self.levels):
            return None
        if not i:
            return Contact((Q(0), Q(0)), (Q(0), Q(0)))
        return self.segments[i - 1]

    def at(self, cutoff):
        hit = self.contact(cutoff)
        if hit is None:
            return {"status": "right_censored", "Ah": None, "Wh": None}
        return {"status": "initial_at_or_below" if -cutoff <= self.levels[0] else "crossed",
                "Ah": value(hit.charge, cutoff), "Wh": value(hit.work, cutoff**2)}


def difference(a, b):
    return None if a is None or b is None else tuple(x - y for x, y in zip(a, b, strict=True))


def classification(zero, donor, squared):
    if zero is None or donor is None:
        return "censored"
    a, b = abs(value(zero, squared)), abs(value(donor, squared))
    return "donor" if b < a else "zero" if b > a else "tie"


def compare_work(errors, lo, hi):
    a, b = errors["zero"], errors["donor"]
    start, stop = lo**2, hi**2
    cuts = {start, stop}
    if a is not None and b is not None:
        for sign in (-1, 1):
            constant, slope = (x + sign * y for x, y in zip(a, b, strict=True))
            if slope:
                root = -constant / slope
                if start < root < stop:
                    cuts.add(root)
    return [{"cutoff_V2": [x, y], "lower_absolute_error": classification(a, b, (x + y) / 2)}
            for x, y in pairwise(sorted(cuts))]


def sqrt_bounds(square, scale):
    n = isqrt((square.numerator * scale**2) // square.denominator)
    return n, n + (Q(n, scale)**2 < square)


def summary(rows, points, scale):
    widths = {k: [0, 0] for k in ("donor", "zero", "tie", "censored")}
    maxima = {arm: {"Ah": None, "Wh": None} for arm in ARMS}
    contacts = Counter()

    def include(arm, metric, xs):
        prior = maxima[arm][metric]
        maxima[arm][metric] = max(*xs, Q(0) if prior is None else prior)

    for row in rows:
        lo, hi = map(Q, row["cutoff_V"])
        for span in row["work_comparison"]:
            x, y = map(Q, span["cutoff_V2"])
            a, b = sqrt_bounds(x, scale)
            c, d = sqrt_bounds(y, scale)
            total = widths[span["lower_absolute_error"]]
            total[0] += max(0, c - b)
            total[1] += d - a
        for metric, limits in (("Ah", (lo, hi)), ("Wh", (lo**2, hi**2))):
            for arm, line in row["signed_error"][metric].items():
                if line is not None:
                    coefficients = tuple(map(Q, line))
                    include(arm, metric, [abs(value(coefficients, x)) for x in limits])
    for point in points.values():
        for arm in ARMS:
            for metric in ("Ah", "Wh"):
                p, o = point[arm][metric], point["observed"][metric]
                if p is not None and o is not None:
                    include(arm, metric, [abs(Q(p) - Q(o))])
        contacts[classification(
            None if point["zero"]["Wh"] is None or point["observed"]["Wh"] is None else
            (Q(point["zero"]["Wh"]) - Q(point["observed"]["Wh"]), Q(0)),
            None if point["donor"]["Wh"] is None or point["observed"]["Wh"] is None else
            (Q(point["donor"]["Wh"]) - Q(point["observed"]["Wh"]), Q(0)), Q(0)
        )] += 1
    return {"voltage_span_units": widths, "absolute_error_suprema": maxima, "breakpoint_comparisons": dict(contacts)}


def analyze(curves, bounds, landmarks, scale):
    tapes = {role: FirstPassage(profile) for role, profile in curves.items()}
    events = sorted(set(landmarks) | {-v for tape in tapes.values() for v in tape.levels if bounds[0] <= -v <= bounds[1]})
    points = {str(v): {name: profile.at(v) for name, profile in tapes.items()} for v in events}
    rows = []
    for lo, hi in pairwise(events):
        midpoint = (lo + hi) / 2
        active = {name: tape.contact(midpoint) for name, tape in tapes.items()}
        signed = {}
        for metric, attr in (("Ah", "charge"), ("Wh", "work")):
            observed = getattr(active["observed"], attr, None)
            signed[metric] = {a: difference(getattr(active[a], attr, None), observed) for a in ARMS}
        rows.append({"cutoff_V": [lo, hi], "signed_error": signed, "work_comparison": compare_work(signed["Wh"], lo, hi)})
    return {"open_intervals": rows, "breakpoints": points, "summary": summary(rows, points, scale)}
