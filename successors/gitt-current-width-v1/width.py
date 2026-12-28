"""Optimize the shared radius fraction for the intersample integrals."""

from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import combinations, count, permutations
from math import lcm

from constraints import blocks, branch_bound
from offsets import gap


def interval_graph(rows, files, offset_span, rate):
    edges = []
    for i, j, lo, hi in blocks(rows, files):
        center, radius = (lo + hi) / 2, (hi - lo) / 2
        edges.extend(((i, j, center, -radius), (j, i, -center, -radius)))
    edges.extend((i, j, -offset_span, Q(0)) for i, j in permutations(range(files), 2))

    choices = []
    for (i, a), (j, b) in combinations(enumerate(rows, files), 2):
        distance = gap(a, b) / rate
        if not distance:
            continue
        if a.file == b.file:
            lo, hi = b.charge[0] - a.charge[0], b.charge[1] - a.charge[1]
        else:
            lo = b.charge[0] - a.charge[1] - offset_span
            hi = b.charge[1] - a.charge[0] + offset_span
        if lo >= distance or hi <= -distance:
            continue
        if lo >= 0:
            edges.append((i, j, distance, Q(0)))
        elif hi <= 0:
            edges.append((j, i, distance, Q(0)))
        else:
            choices.append((i, j, distance))
    return edges, choices


def minimize_width(rows, files, offset_span, rate):
    fixed, cuts = interval_graph(rows, files, offset_span, rate)
    scale = lcm(*(v.denominator for _, _, a, b in fixed for v in (a, b)),
                *(value.denominator for _, _, value in cuts))
    arcs = tuple((i, j, int(a * scale), int(b * scale)) for i, j, a, b in fixed)
    cuts = [(i, j, int(value * scale)) for i, j, value in cuts]
    order = count()
    seen, pending = set(), []
    examined = 0

    def enqueue(directions, lower):
        if directions in seen:
            return
        seen.add(directions)
        answer = branch_bound(arcs + directions, files + len(rows), lower, Q(1), True)
        if answer is not None:
            point, positions = answer
            heappush(pending, (point, next(order), directions, positions))

    enqueue((), Q(0))
    while pending:
        point, _, directions, positions = heappop(pending)
        examined += 1
        conflicts = [(distance * point.denominator - abs(positions[j] - positions[i]), i, j, distance)
                     for i, j, distance in cuts if distance * point.denominator > abs(positions[j] - positions[i])]
        if not conflicts:
            origin = min(positions[:files])
            coordinates = [Q(value - origin, scale * point.denominator) for value in positions]
            return point, coordinates, examined
        _, i, j, distance = max(conflicts)
        for u, v in ((i, j), (j, i)):
            enqueue(tuple(sorted((*directions, (u, v, distance, 0)))), point)
    return None, None, examined
