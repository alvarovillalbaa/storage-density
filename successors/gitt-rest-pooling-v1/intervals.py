"""Exact directed range and shape bounds for independently attainable intervals."""

from fractions import Fraction as Q
from itertools import combinations


def common(box):
    lower, upper = max(lo for lo, _ in box), min(hi for _, hi in box)
    return [lower, upper] if lower <= upper else None


def minimum_span(box):
    ceiling = min(hi for _, hi in box)
    chosen = [max(lo, ceiling) for lo, _ in box]
    return max(chosen) - min(chosen), chosen


def increasing_rate(box, times):
    requirements = [Q(0)]
    for i, j in combinations(range(len(box)), 2):
        if box[i][0] > box[j][1]:
            return None
        requirements.append((box[j][0] - box[i][1]) / (times[j] - times[i]))
    rate = max(requirements)
    witness = [max(lo - rate * max(t - point, 0) for t, (lo, _) in zip(times, box, strict=True))
               for point in times]
    return rate, witness


def trend(box, times, direction):
    if direction == "nondecreasing":
        return increasing_rate(box, times)
    reverse = [(-hi, -lo) for lo, hi in box]
    card = increasing_rate(reverse, times)
    return (card[0], [-x for x in card[1]]) if card is not None else None


def compare(inner, outer, times):
    intersection_inner, intersection_outer = common(inner), common(outer)
    outer_span, _ = minimum_span(outer)
    span, witness = minimum_span(inner)
    slopes = {}
    for direction in ("nondecreasing", "nonincreasing"):
        fringe = trend(outer, times, direction)
        available = trend(inner, times, direction)
        slopes[direction] = {
            "status": "compatible" if available is not None else ("excluded" if fringe is None else "unresolved"),
            "minimum_rate_bracket": [fringe[0], available[0] if available is not None else None]
                                    if fringe is not None else None,
            "inner_witness": available[1] if available is not None else None,
        }
    return {"constant_status": ("compatible" if intersection_inner is not None
                                else ("excluded" if intersection_outer is None else "unresolved")),
            "constant_inner": intersection_inner, "constant_outer": intersection_outer,
            "min_spread_V_per_sqrt_s": [outer_span, span], "min_spread_inner_witness": witness,
            "monotone": slopes}
