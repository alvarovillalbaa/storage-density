"""Exact phase coverage on a clipped, piecewise-linear voltage prefix."""

from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from math import ceil


def sublevel_windows(trace, deadline, level):
    first = bisect_left(trace.negative_minimum, -level)
    if first == len(trace.time):
        return
    last = bisect_right(trace.time, deadline) - 1
    run = None
    for i in range(max(0, first - 1), min(last + 1, len(trace.time) - 1)):
        left, right = trace.time[i:i + 2]
        v, w = trace.voltage[i:i + 2]
        if right > deadline:
            w = v + (w - v) * (deadline - left) / (right - left)
            right = deadline
        if v > level and w > level:
            if run is not None:
                yield run
                run = None
            continue
        if v > level:
            left += (right - left) * (v - level) / (v - w)
        elif w > level:
            right = left + (right - left) * (level - v) / (w - v)
        if run is not None and left <= run[1]:
            run = run[0], right
        else:
            if run is not None:
                yield run
            run = left, right
    if run is not None:
        yield run


def gap(windows, period):
    """Return a phase with no qualifying reads, or None for complete coverage."""
    projected = []
    for start, end in windows:
        width = end - start
        if width >= period:
            return None
        low = start % period
        high = low + width
        if high > period:
            projected.extend(((low, period), (Q(0), high - period)))
        else:
            projected.append((low, high))
    covered = Q(0)
    for start, end in sorted(projected):
        if start > covered:
            return (covered + start) / 2
        covered = max(end, covered)
    return None if covered == period else (covered + period) / 2


def missing_phase(trace, deadline, period, code, bias, scale):
    if deadline < period:
        return (max(Q(0), deadline) + period) / 2
    return gap(sublevel_windows(trace, deadline, Q(code, scale) - bias), period)


def guard(trace, touch, delay, period, bias, scale):
    deadline = touch - delay
    if deadline < period:
        return {"minimum_mV": None, "last_period_mV": None,
                "fail_phase_s": (max(Q(0), deadline) + period) / 2}
    start = deadline - period
    before = bisect_right(trace.time, start)
    after = bisect_left(trace.time, deadline)
    max_voltage = max(trace.bracket(start)[1], trace.bracket(deadline)[1],
                      max(trace.voltage[before:after], default=Q(0)))
    last_period = ceil(scale * (max_voltage + bias))
    lo, hi = trace.guard(touch, delay, bias, scale), last_period
    while lo < hi:
        middle = (lo + hi) // 2
        if missing_phase(trace, deadline, period, middle, bias, scale) is None:
            hi = middle
        else:
            lo = middle + 1
    miss = missing_phase(trace, deadline, period, lo - 1, bias, scale)
    if miss is None or missing_phase(trace, deadline, period, lo, bias, scale) is not None:
        raise ValueError("minimum sampled guard and predecessor gap")
    return {"minimum_mV": lo, "last_period_mV": last_period, "fail_phase_s": miss}
