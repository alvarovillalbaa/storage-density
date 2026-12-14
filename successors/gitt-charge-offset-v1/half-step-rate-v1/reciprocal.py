"""Maximize reciprocal slope variation with a fixed charge-offset span."""

from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import combinations, count, permutations

from offsets import gap


def separations(rows, uncertain):
    cap = None
    pairs = []
    for a, b in combinations(rows, 2):
        g = gap(a, b)
        if not g:
            continue
        if uncertain and a.file == b.file:
            lo, hi = b.charge[0] - a.charge[0], b.charge[1] - a.charge[1]
        elif uncertain:
            lo, hi = b.charge[0] - a.charge[1], b.charge[1] - a.charge[0]
        else:
            lo = hi = b.middle - a.middle
        if a.file == b.file:
            candidate = max(hi, -lo) / g
            cap = candidate if cap is None else min(cap, candidate)
        else:
            pairs.append((a.file, b.file, lo, hi, g))
    if cap is None or cap <= 0:
        raise ValueError("Expected a positive finite same-file reciprocal bound")
    return cap, pairs


def maximum_branch(arcs, n, upper):
    s = upper
    while s >= 0:
        x = [Q(0)] * n
        back = [None] * n
        fixed = [(arc, arc[2] + arc[3] * s) for arc in arcs]
        for _ in range(n):
            changed = None
            for arc, weight in fixed:
                i, j, _, _ = arc
                if x[i] + weight > x[j]:
                    x[j] = x[i] + weight
                    back[j] = arc
                    changed = j
            if changed is None:
                return s, tuple(x)
        for _ in range(n):
            changed = back[changed][0]
        root = changed
        cycle = [back[root]]
        while cycle[-1][0] != root:
            cycle.append(back[cycle[-1][0]])
        intercept = sum(arc[2] for arc in cycle)
        coefficient = sum(arc[3] for arc in cycle)
        if intercept + coefficient * s <= 0:
            raise ValueError("Positive cycle must exclude the proposed parameter")
        if not coefficient:
            return None
        s = -intercept / coefficient
    return None


def maximize(rows, uncertain, span, size):
    upper, pairs = separations(rows, uncertain)
    base = tuple((a, b, -span, Q(0)) for a, b in permutations(range(size), 2))
    serial = count()
    pending = [(-upper, next(serial), (), (Q(0),) * size)]
    seen = {()}
    visited = 0
    while pending:
        value, _, active, x = heappop(pending)
        visited += 1
        s = -value
        collisions = [
            (g * s - max(d + hi, -d - lo), i, j, lo, hi, g)
            for i, j, lo, hi, g in pairs if (d := x[j] - x[i]) + hi < g * s and -d - lo < g * s
        ]
        if not collisions:
            if s <= 0:
                raise ValueError("Expected attainable finite slope-rate witness")
            return {"minimum_rate": 1 / s, "reciprocal": s, "offsets_mAh": x, "states_visited": visited}
        _, i, j, lo, hi, g = max(collisions)
        for arc in ((i, j, -hi, g), (j, i, lo, g)):
            branch = tuple(sorted((*active, arc)))
            if branch in seen:
                continue
            seen.add(branch)
            candidate = maximum_branch(base + branch, size, s)
            if candidate is not None:
                bound, offsets = candidate
                heappush(pending, (-bound, next(serial), branch, offsets))
    raise ValueError("Half-step comparison has no finite witnessed rate")
