"""Joint pulse charge constraints and a finite direction search."""

from fractions import Fraction as Q
from heapq import heappop, heappush
from itertools import combinations, count, permutations
from math import lcm

from offsets import gap


def blocks(rows, files):
    previous = [(f, (Q(0), Q(0))) for f in range(files)]
    result = []
    for index, row in enumerate(rows, files):
        start, (a, b) = previous[row.file]
        lo, hi = row.charge[0] - a, row.charge[1] - b
        if lo > hi:
            raise ValueError("Cumulative current envelope must grow by a valid interval")
        result.append((start, index, lo, hi))
        previous[row.file] = index, row.charge
    return result


def graph(rows, files, span_limit, rate, high):
    primary = []
    for i, j, lo, hi in blocks(rows, files):
        primary.extend(((i, j, lo, Q(0)), (j, i, -hi, Q(0))))
    # The single parameter is span for a fixed rate and reciprocal rate
    # for a fixed span. All nonzero coefficients have the same sign.
    box = (Q(0), Q(-1)) if rate is not None else (-span_limit, Q(0))
    primary.extend((i, j, *box) for i, j in permutations(range(files), 2))
    pairs = []
    for (i, a), (j, b) in combinations(enumerate(rows, files), 2):
        delta = gap(a, b)
        if delta == 0:
            continue
        constant, coefficient = (delta / rate, Q(0)) if rate is not None else (Q(0), delta)
        worst = constant + coefficient * high
        if a.file == b.file:
            lo, hi = b.charge[0] - a.charge[0], b.charge[1] - a.charge[1]
        else:
            lo, hi = b.charge[0] - a.charge[1] - span_limit, b.charge[1] - a.charge[0] + span_limit
        if lo >= worst or hi <= -worst:
            continue
        if lo >= 0:
            primary.append((i, j, constant, coefficient))
        elif hi <= 0:
            primary.append((j, i, constant, coefficient))
        else:
            pairs.append((i, j, constant, coefficient))
    return primary, pairs


def branch_bound(arcs, size, point, stop, minimize):
    direction = 1 if minimize else -1
    while direction * point <= direction * stop:
        p, q = point.numerator, point.denominator
        weighted = [(i, j, a * q + b * p, a, b) for i, j, a, b in arcs]
        place = [0] * size
        back = [None] * size
        for _ in range(size):
            moved = None
            for i, j, weight, a, b in weighted:
                candidate = place[i] + weight
                if candidate > place[j]:
                    place[j] = candidate
                    back[j] = (i, a, b)
                    moved = j
            if moved is None:
                return point, place
        for _ in range(size):
            moved = back[moved][0]
        home = moved
        i, intercept, gradient = back[home]
        while i != home:
            i, a, b = back[i]
            intercept += a
            gradient += b
        if intercept * q + gradient * p <= 0:
            raise ValueError("Expected strictly positive circuit")
        if not gradient:
            break
        point = Q(-intercept, gradient)
    return None


def optimize(rows, files, lower, upper, span_limit, rate=None):
    minimize = rate is not None
    start, stop = (lower, upper) if minimize else (upper, lower)
    size = files + len(rows)
    primary, pairs = graph(rows, files, span_limit, rate, upper)
    scale = lcm(*(x.denominator for _, _, a, b in primary + pairs for x in (a, b)))
    fixed, cuts = (tuple((i, j, int(a * scale), int(b * scale)) for i, j, a, b in edges)
                   for edges in (primary, pairs))
    serial = count()
    queue = []
    seen = set()
    states = 0

    def enqueue(active, bound):
        if active in seen:
            return
        seen.add(active)
        answer = branch_bound(fixed + active, size, bound, stop, minimize)
        if answer is not None:
            point, potential = answer
            heappush(queue, (point if minimize else -point, next(serial), active, potential))
    enqueue((), start)
    while queue:
        key, _, active, potential = heappop(queue)
        states += 1
        point = key if minimize else -key
        p, q = point.numerator, point.denominator
        conflicts = [(demand - abs(potential[j] - potential[i]), i, j, a, b)
                     for i, j, a, b in cuts if (demand := a * q + b * p) > abs(potential[j] - potential[i])]
        if not conflicts:
            origin = min(potential[:files])
            x = [Q(value - origin, q * scale) for value in potential]
            return point, x, states
        _, i, j, a, b = max(conflicts)
        for edge in ((i, j, a, b), (j, i, a, b)):
            enqueue(tuple(sorted((*active, edge))), point)
    raise ValueError("Earlier trapezoidal witness must fit the joint path model")
