"""Charge-supported interpolation and exact common-translation minimax."""

from bisect import bisect_left
from fractions import Fraction as Q
from itertools import pairwise


def interpolate(curve, q, field):
    i = bisect_left(curve, q, key=lambda row: row["q_mAh"])
    if i < len(curve) and curve[i]["q_mAh"] == q:
        return curve[i][field]
    if not 0 < i < len(curve):
        raise ValueError("charge outside interpolation support")
    a, b = curve[i - 1], curve[i]
    t = (q - a["q_mAh"]) / (b["q_mAh"] - a["q_mAh"])
    return a[field] + t * (b[field] - a[field])


def excursion(short, long, shift):
    q = short["q_mAh"] + shift
    old = interpolate(long, q, "v30_mV")
    late = interpolate(long, q, "v180_mV")
    return {"pulse_step": short["pulse_step"], "campaign_mV": short["v30_mV"] - old,
            "long_rest_mV": old - late, "combined_mV": short["v30_mV"] - late}


def affine_minimum(left, right):
    """Minimum of the maximum absolute affine discrepancy on the unit interval."""
    lines = [(sign * (b - a), sign * a) for a, b in zip(left, right, strict=True) for sign in (-1, 1)]
    rises = [(m, c) for m, c in lines if m > 0]
    falls = [(m, c) for m, c in lines if m < 0]
    # At level z all rising lines set upper limits on x, falling lines lower limits.
    lower = max(c + min(m, 0) for m, c in lines)
    level = max(((m * d - n * c) / (m - n) for m, c in rises for n, d in falls), default=lower)
    height = max(lower, level)
    t = max(((height - c) / m for m, c in falls), default=Q(0))
    return height, max(t, Q(0))


def partition(short, long, radius):
    return sorted({-radius, radius} | {b["q_mAh"] - a["q_mAh"] for a in short for b in long
                                      if abs(b["q_mAh"] - a["q_mAh"]) < radius})


def best_shift(short, long, radius):
    breaks = partition(short, long, radius)
    defects = [[r["v30_mV"] - interpolate(long, r["q_mAh"] + p, "v30_mV") for r in short] for p in breaks]
    best = None
    for (lo, hi), (left, right) in zip(pairwise(breaks), pairwise(defects), strict=True):
        level, t = affine_minimum(left, right)
        item = level, lo + (hi - lo) * t
        best = item if best is None else min(best, item)
    return best


def compare(short, long, band):
    lo, hi = long[0]["q_mAh"], long[-1]["q_mAh"]
    radius = min(short[0]["q_mAh"], lo)
    on_hull = [row for row in short if lo <= row["q_mAh"] <= hi]
    in_band = [row for row in on_hull if lo + radius <= row["q_mAh"] <= hi - radius]
    if not in_band:
        raise ValueError("no supported short-run knots for the entire offset range")
    equal = [excursion(row, long, 0) for row in on_hull]
    core = [excursion(row, long, 0) for row in in_band]
    minimum, shift = best_shift(in_band, long, radius)
    shifted = [excursion(row, long, shift) for row in in_band]
    return {
        "equal_throughput": {
            "points": equal,
            "campaign_above_band": sum(abs(r["campaign_mV"]) > band for r in equal),
            "campaign_dominates_remaining": sum(abs(r["campaign_mV"]) > abs(r["long_rest_mV"]) for r in equal)
        },
        "common_translation": {
            "radius_mAh": radius, "attaining_shift_mAh": shift, "best_max_abs_campaign_mV": minimum,
            "unshifted_max_abs_campaign_mV": max(abs(r["campaign_mV"]) for r in core),
            "points": shifted
        }
    }
