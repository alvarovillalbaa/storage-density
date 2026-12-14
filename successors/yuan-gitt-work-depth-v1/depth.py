"""Evaluate exact work gaps and depth lengths on sampled affine work curves."""

from bisect import bisect_left
from fractions import Fraction as Q
from hashlib import sha256
from heapq import merge
from itertools import groupby

UNIT = 10**24


def oriented(points, reverse=False):
    """Turn cumulative charge and work into a curve measured from reversal."""
    if reverse:
        end_q, end_w = points[-1]
        return [(end_q - q, end_w - w) for q, w in reversed(points)]
    return points


def scan_values(points, knots):
    right = 1
    for q in knots:
        while points[right][0] < q:
            right += 1
        lo, a = points[right - 1]
        hi, b = points[right]
        yield Q(b) if q == hi else a + Q((b - a) * (q - lo), hi - lo)


def depth_knots(branches, queries):
    end = max(queries)
    sources = ([q for q, _ in points[:bisect_left(points, (end,))]] for points in branches)
    return [q for q, _ in groupby(merge(*sources, sorted(queries)))]


def positive_length(lo, hi, a, b):
    if a <= 0 and b <= 0:
        return 0
    if a >= 0 and b >= 0:
        return hi - lo
    return (hi - lo) * max(a, b) / abs(b - a)


class Profile:
    def __init__(self, radius_mV):
        self.radius = Q(radius_mV, 1000)
        self.minimum = self.maximum = None
        self.positive = self.negative = self.equal = Q(0)
        self.robust_positive = self.robust_negative = Q(0)
        self.depth = self.work = 0

    def add(self, q, work):
        # Work and charge use the same decimal scale. Use the first slope at zero.
        if q == 0:
            return
        gap = 1000 * work / q
        if self.minimum is None:
            self.minimum = self.maximum = (gap, Q(0))
        if gap < self.minimum[0]:
            self.minimum = gap, q
        if gap > self.maximum[0]:
            self.maximum = gap, q
        p, earlier = self.depth, self.work
        self.positive += positive_length(p, q, earlier, work)
        self.negative += positive_length(p, q, -earlier, -work)
        if earlier == work == 0:
            self.equal += q - p
        self.robust_positive += positive_length(p, q, earlier - p * self.radius, work - q * self.radius)
        self.robust_negative += positive_length(p, q, -earlier - p * self.radius, -work - q * self.radius)
        self.depth, self.work = q, work

    def report(self, offsets):
        q, work = self.depth, self.work
        if self.positive + self.negative + self.equal != q:
            raise ValueError("sign lengths partition common support")
        full = 1000 * work / q
        return {
            "gap_range_mV": [self.minimum[0], self.maximum[0]],
            "first_extreme_depths_mAh": [Q(1000 * item[1], UNIT) for item in (self.minimum, self.maximum)],
            "full_depth_gap_mV": full,
            "full_depth_independent_bias_limit_mV_per_branch": abs(full) / offsets,
            "uniform_positive_gap_bias_limit_mV_per_branch": self.minimum[0] / offsets if self.minimum[0] > 0 else None,
            "nominal_depth_fractions": {"positive": self.positive / q, "negative": self.negative / q, "equal": self.equal / q},
            "bias_guaranteed_depth_fractions": {
                "positive": self.robust_positive / q, "negative": self.robust_negative / q,
                "unresolved": (q - self.robust_positive - self.robust_negative) / q,
            },
        }


def summarize(points, anchors, bias, encode):
    profiles = (Profile(2 * bias), Profile(2 * bias), Profile(4 * bias))
    curve = sha256()
    count = 0
    for q, work in points:
        curve.update(encode([q, *work]))
        if q in anchors and work != anchors[q]:
            raise ValueError(f"inherited work differs at matched depth {q}")
        short = work[0] - work[1]
        long = work[2] - work[3]
        for profile, value in zip(profiles, (short, long, short - long), strict=True):
            profile.add(q, value)
        count += 1
    return {"knots": count, "curve_sha256": curve.hexdigest(),
            "gaps": {name: profile.report(offsets) for name, profile, offsets in
                     zip(("short", "long", "short_minus_long"), profiles, (2, 2, 4), strict=True)}}
