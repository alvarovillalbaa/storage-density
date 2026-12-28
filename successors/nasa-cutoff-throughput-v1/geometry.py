"""First-crossing geometry for a two-feature, nonnegative drop."""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, groupby
from typing import NamedTuple


class Line(NamedTuple):
    intercept: Q
    slope: Q

    def at(self, x):
        return self.intercept + self.slope * x

    def intersection(self, other):
        return (self.intercept - other.intercept) / (other.slope - self.slope)


class Envelope(NamedTuple):
    starts: tuple
    lines: tuple

    def at(self, x):
        return self.lines[bisect_right(self.starts, x) - 1].at(x)

    def limits(self, a, b):
        ends = [self.at(a), self.at(b)]
        return min(*ends, *(self.at(x) for x in self.starts if a < x < b)), max(ends)

    def pieces(self, a, b):
        left = max(0, bisect_right(self.starts, a) - 1)
        for j in range(left, len(self.lines)):
            begin = max(a, self.starts[j])
            end = min(b, self.starts[j + 1]) if j + 1 < len(self.starts) else b
            if begin >= end:
                break
            yield begin, end, self.lines[j]


def envelope(lines):
    """Increasing slopes form the upper convex envelope on [0, 1]."""
    hull, cuts = [], []
    for _, group in groupby(sorted(lines, key=lambda row: row.slope), key=lambda row: row.slope):
        line = max(group, key=lambda row: row.intercept)
        while hull:
            x = hull[-1].intersection(line)
            if len(hull) == 1 or x > cuts[-1]:
                break
            hull.pop()
            cuts.pop()
        if hull:
            cuts.append(x)
        hull.append(line)
    left = bisect_right(cuts, 0)
    right = bisect_right(cuts, 1)
    return Envelope((Q(0), *cuts[left:right]), tuple(hull[left:right + 1]))


class Timing(NamedTuple):
    strictly_before: Envelope | None
    at_start: Line
    by_end: Envelope


def active_intervals(timing, censors, a, b=None):
    """Slice at a, or relax an entire weight cell [a,b]."""
    def limits(curve):
        if b is None:
            return curve.at(a), curve.at(a)
        if isinstance(curve, Line):
            x, y = curve.at(a), curve.at(b)
            return min(x, y), max(x, y)
        return curve.limits(a, b)

    floor = max(Q(0), *(limits(curve)[0] for curve in censors)) if censors else Q(0)
    windows = []
    for case in timing:
        strict = floor
        if case.strictly_before is not None:
            strict = max(strict, limits(case.strictly_before)[0])
        inclusive = limits(case.at_start)[0]
        start = max(strict, inclusive)
        end = limits(case.by_end)[1]
        opened = start == strict
        if start < end or (start == end and not opened):
            windows.append((start, end, opened))
    return windows


def overlap(windows):
    """Maximize the number of inverse magnitudes in closed-right intervals."""
    begins = Counter(a for a, _, _ in windows)
    opens = Counter(a for a, _, open_left in windows if open_left)
    ends = Counter(b for _, b, _ in windows)
    points = sorted(begins.keys() | ends.keys())
    best = (0, Q(0), Q(0))
    live = 0
    for j, x in enumerate(points):
        at = live + begins[x] - opens[x]
        best = max(best, (at, Q(0), -x))
        live += begins[x] - ends[x]
        if j + 1 < len(points):
            next_x = points[j + 1]
            best = max(best, (live, next_x - x, -(x + next_x) / 2))
    count, _, negative_inverse = best
    return count, -negative_inverse


def pair_cuts(one, two):
    """Intersect only simultaneously active sections."""
    i = j = 0
    while i < len(one) and j < len(two):
        a, b, first = one[i]
        c, d, second = two[j]
        low, high = max(a, c), min(b, d)
        if low < high and first.slope != second.slope:
            crossing = first.intersection(second)
            if low < crossing < high:
                yield crossing
        i += b <= d
        j += d <= b


def partitions(timing, censors, a, b):
    """All order changes of the open/closed boundaries of a score slice."""
    active = [[(a, b, Line(Q(0), Q(0)))]]
    for case in timing:
        active.append([(a, b, case.at_start)])
        for curve in (case.strictly_before, case.by_end):
            if curve is not None:
                active.append(list(curve.pieces(a, b)))
    active.extend(list(curve.pieces(a, b)) for curve in censors)
    cuts = {a, b}
    cuts.update(x for curve in active for low, high, _ in curve for x in (low, high))
    for one, two in combinations(active, 2):
        cuts.update(pair_cuts(one, two))
    return sorted(cuts)


def optimize(timing, censors, plan):
    best = (0, Q(0), Q(0))
    counts = Counter()
    seen = {}

    def sample(w):
        nonlocal best
        if w not in seen:
            count, inverse = overlap(active_intervals(timing, censors, w))
            seen[w] = count
            if count > best[0]:
                best = count, w, inverse
        return seen[w]

    divisions = plan["mixture_seed_divisions"]
    for i in range(divisions + 1):
        sample(Q(i, divisions))

    def visit(a, b, depth):
        upper, _ = overlap(active_intervals(timing, censors, a, b))
        if upper <= best[0]:
            counts["bounded_cells"] += 1
            return ["relaxed", upper]
        middle = (a + b) / 2
        at_middle = sample(middle)
        if upper == at_middle:
            counts["bounded_cells"] += 1
            return ["relaxed", upper]
        if depth < plan["max_relaxation_depth"]:
            return [visit(a, middle, depth + 1), visit(middle, b, depth + 1)]
        cuts = partitions(timing, censors, a, b)
        exact = max(sample(cut) for cut in cuts)
        exact = max(exact, *(sample((left + right) / 2) for left, right in zip(cuts, cuts[1:])))
        assert exact <= upper
        counts["enumerated_cells"] += 1
        counts["critical_mixtures"] += len(cuts)
        return ["arrangement", exact, len(cuts)]

    certificate = visit(Q(0), Q(1), 0)
    count, mixture, inverse = best
    return {"timely": count, "mixture": mixture, "inverse_magnitude": inverse,
            "evaluated_mixtures": len(seen), "counts": dict(counts), "certificate": certificate}
