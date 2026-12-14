"""Exact charge-difference constraints and sharp initial-offset spans."""

from fractions import Fraction as Q
from itertools import combinations
from math import lcm


def graph(labels, samples, halfwidth, droop):
    """All edge weights are lower bounds on destination minus source."""
    count = len(labels)
    links = {}
    recent = {label: (i, Q(0), Q(0)) for i, label in enumerate(labels)}
    for j, row in enumerate(samples, count):
        head, lo, hi = recent[row["label_min"]]
        lower, upper = row["integrated_mAh"]
        links[head, j] = lower - lo
        links[j, head] = hi - upper
        recent[row["label_min"]] = j, lower, upper
    for (i, a), (j, b) in combinations(enumerate(samples, count), 2):
        if a["delay_s"] != b["delay_s"]:
            continue
        gap = a["voltage_mV"] - b["voltage_mV"]
        if abs(gap) <= 2 * halfwidth:
            continue
        edge = (i, j) if gap > 0 else (j, i)
        value = (abs(gap) - 2 * halfwidth) / droop if droop else Q(0)
        if edge not in links or value > links[edge]:
            links[edge] = value
    return links


def longest(edges, n, origin=None):
    values = [0] * n if origin is None else [None] * n
    if origin is not None:
        values[origin] = 0
    previous = [None] * n
    for _ in range(n):
        changed = None
        for u, v, weight in edges:
            if values[u] is None:
                continue
            next_value = values[u] + weight
            if values[v] is None or next_value > values[v]:
                values[v] = next_value
                previous[v] = u
                changed = v
        if changed is None:
            return values, previous, None
    at = changed
    for _ in range(n):
        at = previous[at]
    reverse = [at]
    node = previous[at]
    while node != at:
        reverse.append(node)
        node = previous[node]
    return None, None, list(reversed(reverse))


def support_path(previous, start, end):
    path = [end]
    while path[-1] != start:
        parent = previous[path[-1]]
        if parent is None or parent in path:
            raise ValueError("No simple tight path to a file origin")
        path.append(parent)
    return list(reversed(path))


def offset_span(values, files):
    origins = values[:files]
    return max(origins) - min(origins)


def solve(links, n, files):
    scale = lcm(*(value.denominator for value in links.values()))
    edges = [(u, v, int(weight * scale)) for (u, v), weight in links.items()]
    _, _, cycle = longest(edges, n)
    if cycle is not None:
        return {"status": "excluded", "positive_cycle": cycle}
    potentials, paths = [], []
    for source in range(files):
        values, previous, failed = longest(edges, n, source)
        if failed is not None or any(x is None for x in values):
            raise ValueError("Registered file origins must reach all landmarks")
        potentials.append([Q(x, scale) for x in values])
        paths.append([support_path(previous, source, j) for j in range(files)])
    offsets = [row[:files] for row in potentials]
    minimum = max(offset_span([max(column) for column in zip(*offsets, strict=True)], files), Q(0))
    widest = min(range(files), key=lambda i: min(offsets[i]))
    maximum = -min(offsets[widest])
    if minimum != max(max(row) for row in offsets) or maximum != offset_span(potentials[widest], files):
        raise ValueError("Expected exact attaining offset spans")
    return {"status": "feasible", "offset_span_mAh": [minimum, maximum],
            "origin_potentials_mAh": potentials, "tight_origin_paths": paths}
