"""Maximize continuous timing overlap by following each closed upper boundary."""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction as Q
from typing import NamedTuple

from geometry import Line, active_intervals, envelope, overlap


class Interval(NamedTuple):
    low: Q
    high: Q
    low_closed: bool = True
    high_closed: bool = True


def restrict(interval, intercept, slope, strict):
    if not slope:
        return interval if (intercept > 0 if strict else intercept >= 0) else None
    crossing = -intercept / slope
    low, high, lc, hc = interval
    if slope > 0 and crossing >= low:
        lc = not strict and (lc or crossing > low)
        low = crossing
    elif slope < 0 and crossing <= high:
        hc = not strict and (hc or crossing < high)
        high = crossing
    if low < high or (low == high and lc and hc):
        return Interval(low, high, lc, hc)
    return None


def active(curve, x):
    return curve.lines[bisect_right(curve.starts, x) - 1]


def shorten(base, left, right, strict):
    return restrict(base, left.intercept - right.intercept, left.slope - right.slope, strict)


def union_append(intervals, section):
    if intervals:
        previous = intervals[-1]
        if previous.high == section.low and (previous.high_closed or section.low_closed):
            intervals[-1] = Interval(previous.low, section.high, previous.low_closed, section.high_closed)
            return
    intervals.append(section)


def eligible(upper, event, floor):
    if event.strictly_before is None:
        early_starts = ()
    else:
        early_starts = event.strictly_before.starts
    cuts = sorted({Q(0), Q(1), *upper.starts, *event.by_end.starts, *floor.starts, *early_starts})
    answer = []
    for a, b in zip(cuts, cuts[1:]):
        centre = (a + b) / 2
        current = active(upper, centre)
        requirements = [(current, active(floor, centre), True),
                        (current, event.at_start, False),
                        (active(event.by_end, centre), current, False)]
        if event.strictly_before is not None:
            requirements.append((current, active(event.strictly_before, centre), True))
        section = Interval(a, b)
        for left, right, strict in requirements:
            section = shorten(section, left, right, strict)
            if section is None:
                break
        if section is not None:
            union_append(answer, section)
    return answer


def max_overlap(intervals):
    start_closed, start_open, end_closed, end_open = (Counter() for _ in range(4))
    for a, b, lc, hc in intervals:
        (start_closed if lc else start_open)[a] += 1
        (end_closed if hc else end_open)[b] += 1
    points = sorted(start_closed.keys() | start_open.keys() | end_closed.keys() | end_open.keys())
    count = 0
    best = (0, Q(0), Q(0))
    for i, x in enumerate(points):
        at = count + start_closed[x] - end_open[x]
        best = max(best, (at, Q(0), -x))
        count = at + start_open[x] - end_closed[x]
        if i + 1 < len(points):
            y = points[i + 1]
            best = max(best, (count, y - x, -(x + y) / 2))
    return best[0], -best[2]


def solve(timing, censors, plan):
    divisions = plan["mixture_seed_divisions"]
    best = (0, Q(0), Q(0))
    for i in range(divisions + 1):
        w = Q(i, divisions)
        n, b = overlap(active_intervals(timing, censors, w))
        if n > best[0]:
            best = n, w, b
    floor = envelope([Line(Q(0), Q(0)), *(x for curve in censors for x in curve.lines)])
    maxima = []
    for event in timing:
        upper = event.by_end
        intervals = [entry for candidate in timing for entry in eligible(upper, candidate, floor)]
        n, w = max_overlap(intervals)
        b = upper.at(w)
        maxima.append((n, w, b))
        if n > best[0]:
            best = n, w, b
    count, mixture, inverse = best
    assert max((row[0] for row in maxima), default=0) == count
    return {"timely": count, "mixture": mixture, "inverse_magnitude": inverse,
            "certificate": maxima, "traced_upper_boundaries": len(maxima)}


def verify(timing, censors, certificate, ceiling):
    assert len(timing) == len(certificate) and max((n for n, _, _ in certificate), default=0) == ceiling
    cache = {}
    for event, (count, w, b) in zip(timing, certificate, strict=True):
        assert 0 <= w <= 1 and b == event.by_end.at(w)
        if count:
            if w not in cache:
                cache[w] = active_intervals(timing, censors, w)
            windows = cache[w]
            assert sum(a < b <= z or (a == b <= z and not opened) for a, z, opened in windows) == count
    return len(certificate)
