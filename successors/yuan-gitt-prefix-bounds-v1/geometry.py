"""Attaining envelopes for monotone concave sampled recovery."""

from fractions import Fraction


def append_hull(hull, point):
    t, y = point
    while len(hull) > 1:
        a, ya = hull[-2]
        b, yb = hull[-1]
        if (yb - ya) * (t - b) > (y - yb) * (b - a):
            break
        hull.pop()
    hull.append(point)


def tangent(hull, t, upper):
    lo, hi = 0, len(hull) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        a, ya = hull[mid]
        b, yb = hull[mid + 1]
        if (upper - ya) * (t - b) <= (upper - yb) * (t - a):
            hi = mid
        else:
            lo = mid + 1
    return hull[lo]


def obstruction(hull, readings, error):
    for (a, ya), (b, yb) in zip(hull, hull[1:]):
        for t in range(a, b + 1):
            if ya * (b - t) + yb * (t - a) > (b - a) * (readings[t] + error):
                return [a, t, b]
    return None


def vertices(hull):
    return [[t, str(y)] for t, y in hull]


def forecast(readings, error, horizon):
    hull = []
    largest_lower = readings[0] - error
    max_num, max_den, limiting = 0, 1, None
    for t, y in enumerate(readings):
        upper = y + error
        if hull:
            a, ya = tangent(hull, t, upper)
            num = upper * (t - a) + (horizon - t) * (upper - ya)
            den = t - a
            if limiting is None or num * max_den < max_num * den:
                max_num, max_den, limiting = num, den, [a, t]
        largest_lower = max(largest_lower, y - error)
        append_hull(hull, (t, largest_lower))
    excluded = obstruction(hull, readings, error)
    if excluded:
        return {"prefix_obstruction": excluded}
    largest_final = Fraction(max_num, max_den)
    if largest_final < largest_lower:
        raise ValueError("Feasible prefix lost its constant tail")
    maximum = hull.copy()
    append_hull(hull, (horizon, largest_lower))
    append_hull(maximum, (horizon, largest_final))
    return {
        "oriented_endpoint_range_uV": [str(largest_lower), str(largest_final)],
        "limiting_pair_s": limiting,
        "min_witness": vertices(hull),
        "max_witness": vertices(maximum),
    }
