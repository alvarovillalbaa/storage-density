"""Exact power and surface-rise rectangles for fixed-duration trace prefixes."""

from fractions import Fraction as Q
from itertools import pairwise, product
from typing import NamedTuple


class Limit(NamedTuple):
    value: Q
    closed: bool


def earlier_extreme(candidates, higher=False):
    return min(candidates, key=lambda p: (-p[0] if higher else p[0], p[1]))


def prefix(trace, mass, duration, offset, shift):
    """Return (minimum value, first attainment time) for V and P, maximum for rise."""
    origin, v_start, i_start, t_start = trace[0]
    if trace[-1][0] - origin < duration:
        return None
    v_start += offset
    initial = (v_start, Q(0)), (v_start * i_start / mass, Q(0)), (Q(0), Q(0))
    voltage, power, rise = initial
    for j, (left, right) in enumerate(pairwise(trace)):
        start = left[0] - origin
        if start >= duration:
            break
        dt = right[0] - left[0]
        end = min(Q(1), (duration - start) / dt)
        v, i = left[1] + offset, left[2]
        dv, di = right[1] - left[1], right[2] - left[2]
        at = start + dt * end
        voltage = earlier_extreme((voltage, (v + dv * end, at)))
        p = ((v + dv * end) * (i + di * end) / mass, at)
        power = earlier_extreme((power, p))
        if dv * di > 0:
            critical = -(dv * i + di * v) / (2 * dv * di)
            if 0 < critical < end:
                p = ((v + dv * critical) * (i + di * critical) / mass, start + dt * critical)
                power = earlier_extreme((power, p))
        t0 = left[3] - t_start + (shift if j else 0)
        t1 = right[3] - t_start + shift
        rise = earlier_extreme((rise, (t0 + (t1 - t0) * end, at)), higher=True)
    return voltage, power, rise


def caps(extrema, duration, cutoff):
    if extrema is None:
        return None
    voltage, power, rise = extrema
    if voltage[0] < cutoff or (voltage[0] == cutoff and voltage[1] < duration):
        return None
    return Limit(power[0], power[1] == duration), Limit(rise[0], rise[1] == duration)


def power_key(limit):
    return limit.value, limit.closed


def rise_key(limit):
    return limit.value, not limit.closed


def intersection(rectangles):
    if any(r is None for r in rectangles):
        return None
    return min((p for p, _ in rectangles), key=power_key), max((t for _, t in rectangles), key=rise_key)


def outer_boundary(rectangles):
    keep = []
    best_power = None
    for power, rise in sorted({r for r in rectangles if r is not None},
                              key=lambda r: (rise_key(r[1]), -r[0].value, not r[0].closed)):
        if best_power is None or power_key(power) > power_key(best_power):
            keep.append((power, rise))
            best_power = power
    return keep


def at_power(rectangles, floor):
    eligible = [rise for p, rise in rectangles if (floor, True) <= power_key(p)]
    return min(eligible, key=rise_key, default=None)


def at_budget(rectangles, ceiling):
    eligible = [p for p, rise in rectangles if ceiling is None
                or ceiling > rise.value or (ceiling == rise.value and rise.closed)]
    return max(eligible, key=power_key, default=None)


def compare(rates, options, floors, budgets):
    shared_by_rate = {rate: intersection([cell[rate] for cell in options]) for rate in rates}
    shared = outer_boundary(shared_by_rate.values())
    individual = outer_boundary(intersection(choice) for choice in product(
        *(tuple(cell[rate] for rate in rates) for cell in options)))
    result = {"shared_by_rate": shared_by_rate}
    for label, boundary in (("one_rate", shared), ("per_specimen", individual)):
        result[label] = {"corners": boundary,
                         "rise_floor_at_W_per_kg": {str(p): at_power(boundary, p) for p in floors},
                         "power_ceiling_at_K": {str(t): at_budget(boundary, t) for t in budgets}}
    return result
