"""Longest nonpositive gap on continuous piecewise-affine work profiles."""

from bisect import bisect_left
from fractions import Fraction as Q


def longest_to_knot(points, reflected=False):
    """Find the widest interval ending at one of the supplied knots."""
    start, first = previous_x, previous_y = next(points)
    levels = [first]
    crossings = [None]
    best = (Q(0), 0, 0)
    for x, y in points:
        if y > levels[-1]:
            levels.append(y)
            crossings.append((previous_x, previous_y, x))
        else:
            i = bisect_left(levels, y)
            left = start
            if i:
                lo, value, hi = crossings[i]
                left = lo + (hi - lo) * Q(y - value, levels[i] - value)
            a, b = (-x, -left) if reflected else (left, x)
            best = max(best, (b - a, -a, -b))
        previous_x, previous_y = x, y
    return best


def longest_window(points):
    """Check both knot orientations so the other endpoint may be interior."""
    forward = longest_to_knot(iter(points))
    reverse = longest_to_knot(((-x, -y) for x, y in reversed(points)), reflected=True)
    _, a, b = max(forward, reverse)
    return -a, -b


def ordinate(points, x):
    index = bisect_left(points, (x,))
    right, b = points[index]
    if x == right:
        return b
    left, a = points[index - 1]
    return a + (b - a) * Q(x - left, right - left)


def adjusted_work(points, threshold_mV):
    if threshold_mV == 0:
        return points
    return [(x, y - Q(x * threshold_mV, 1000)) for x, y in points]
