"""Minimum offset spans for exact unions of forbidden pair differences."""

from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import combinations, count


@dataclass(frozen=True)
class Observation:
    file: int
    pulse: int
    charge: tuple[Q, Q]
    slope: tuple[Q, Q]

    @property
    def middle(self):
        return sum(self.charge) / 2


def gap(a, b):
    return max(Q(0), a.slope[0] - b.slope[1], b.slope[0] - a.slope[1])


def required_rate(rows):
    rate = Q(0)
    for a, b in combinations(rows, 2):
        needed = gap(a, b)
        if needed:
            distance = abs(a.middle - b.middle)
            if not distance:
                return None
            rate = max(rate, needed / distance)
    return rate


def open_union(ranges):
    union = []
    for lo, hi in sorted(ranges):
        if lo >= hi:
            continue
        if union and lo < union[-1][1]:
            union[-1] = union[-1][0], max(hi, union[-1][1])
        else:
            union.append((lo, hi))
    return union


def forbidden(rows, rate, uncertain=False):
    constraints = defaultdict(list)
    for a, b in combinations(rows, 2):
        radius = gap(a, b) / rate
        if not radius:
            continue
        if uncertain:
            if a.file == b.file:
                lo, hi = b.charge[0] - a.charge[0], b.charge[1] - a.charge[1]
            else:
                lo, hi = b.charge[0] - a.charge[1], b.charge[1] - a.charge[0]
        else:
            lo = hi = b.middle - a.middle
        lower, upper = -radius - lo, radius - hi
        if a.file == b.file:
            if lower < 0 < upper:
                raise ValueError("Registered budget must cover the within-file requirement")
        elif lower < upper:
            constraints[a.file, b.file].append((lower, upper))
    return [(a, b, lo, hi) for (a, b), values in sorted(constraints.items()) for lo, hi in open_union(values)]


def potential(bounds, size):
    x = [Q(0)] * size
    for _ in range(size):
        moved = False
        for (i, j), lower in bounds.items():
            needed = x[i] + lower
            if needed > x[j]:
                x[j] = needed
                moved = True
        if not moved:
            return tuple(x)
    return None


def least_span(constraints, size):
    serial = count()
    queue = [(Q(0), next(serial), {}, (Q(0),) * size)]
    visited = {()}
    examined = 0
    while queue:
        span, _, bounds, x = heappop(queue)
        examined += 1
        collisions = [(min(d - lo, hi - d), i, j, lo, hi)
                      for i, j, lo, hi in constraints if lo < (d := x[j] - x[i]) < hi]
        if not collisions:
            return {"span_mAh": span, "initial_offsets_mAh": x, "states_visited": examined}
        _, i, j, lo, hi = max(collisions)
        for edge, limit in (((j, i), -lo), ((i, j), hi)):
            branch = bounds | {edge: limit}
            key = tuple(sorted(branch.items()))
            if key in visited:
                continue
            visited.add(key)
            witness = potential(branch, size)
            if witness is not None:
                heappush(queue, (max(witness), next(serial), branch, witness))
    raise ValueError("Separated file charge coordinates must admit sufficiently large offsets")


def slope_witness(rows, offsets, rate):
    coordinates = [row.middle + offsets[row.file] for row in rows]
    return [
        max(row.slope[0] - rate * abs(x - other) for row, other in zip(rows, coordinates, strict=True))
        for x in coordinates
    ]
