"""Exact gain intervals and maximum overlap for piecewise affine voltage."""

from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q
from typing import NamedTuple


class Window(NamedTuple):
    low: Q
    high: Q | None
    high_closed: bool = False

    def includes(self, gain):
        return (self.low <= gain and
                (self.high is None or gain < self.high or (gain == self.high and self.high_closed)))


def observed_stop(t, v, threshold):
    """Return the exact first in-record crossing, including equality."""
    for j, voltage in enumerate(v):
        if voltage <= threshold:
            if j == 0:
                return t[0]
            return t[j-1] + (t[j]-t[j-1]) * (v[j-1]-threshold) / (v[j-1]-voltage)
    return None


def prefix_minimum(t, v, bound):
    j = bisect_left(t, bound)
    if j == 0 or t[j] == bound:
        at = v[j]
    else:
        at = v[j-1] + (v[j]-v[j-1]) * (bound-t[j-1]) / (t[j]-t[j-1])
    previous = min(v[:j], default=None)
    if previous is not None and previous <= at:
        return previous, True
    return at, False


def gain_window(t, v, cutoff, start, end):
    needed = v[0] - cutoff
    right_min, _ = prefix_minimum(t, v, end)
    best_drop = v[0] - right_min
    if best_drop <= 0:
        return None
    low = needed / best_drop
    left_min, before_start = prefix_minimum(t, v, start)
    early_drop = v[0] - left_min
    if early_drop <= 0:
        return Window(low, None)
    high = needed / early_drop
    if low == high and before_start:
        return None
    return Window(low, high, not before_start)


def censored_cap(v, threshold):
    drop = v[0] - min(v)
    return (v[0]-threshold)/drop if drop > 0 else None


def score(windows, caps, gain):
    return (sum(w.includes(gain) for w in windows),
            sum(cap <= gain for cap in caps))


def prefer(hits, width, gain):
    # None denotes an unbounded slab. Points have zero width.
    return hits, width is None, width or Q(0), -gain


def best_gain(windows, caps=()):
    """Sweep starts and ends. The optional smallest censor cap is excluded."""
    begins = Counter(w.low for w in windows)
    open_ends = Counter(w.high for w in windows if w.high is not None and not w.high_closed)
    closed_ends = Counter(w.high for w in windows if w.high is not None and w.high_closed)
    cap = min(caps, default=None)
    points = {Q(0), *begins, *open_ends, *closed_ends}
    if cap is not None:
        points = {x for x in points if x < cap} | {cap}
    knots = sorted(points)
    best = None
    live = 0
    for j, x in enumerate(knots):
        if x == cap:
            break
        live += begins[x] - open_ends[x]
        at_point = prefer(live, Q(0), x)
        best = at_point if best is None else max(best, at_point)
        live -= closed_ends[x]
        if j+1 == len(knots):
            slab = prefer(live, None, x+1)
        else:
            width = knots[j+1]-x
            slab = prefer(live, width, x+width/2)
        best = max(best, slab)
    hits, _, _, negative_gain = best
    return -negative_gain, hits
