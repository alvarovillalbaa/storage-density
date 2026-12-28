"""Exact interval-curve feasibility under current, origin, and support constraints."""

from fractions import Fraction as Q
from itertools import combinations, permutations
from math import lcm

from alignment import longest


def range_gap(records, train, test):
    return max(Q(0), *(gap for name in test for delay, value in records[name][1].items()
                       for gap in (value - max(records[a][1][delay] for a in train),
                                   min(records[a][1][delay] for a in train) - value)))


def feasible_charge(records, train, test, span, rate, train_eps, test_eps, fixed):
    labels = list(records)
    q = {name: len(labels) + i for i, name in enumerate(labels)}
    o = {name: i for i, name in enumerate(labels)}
    zero = 2 * len(labels)
    links = {(u, v): -span for u, v in permutations(o.values(), 2)}
    allowance = dict.fromkeys(train, train_eps) | dict.fromkeys(test, test_eps)
    for name, (current, _) in records.items():
        links[o[name], q[name]], links[q[name], o[name]] = current[0], -current[1]
    for a, b in combinations(labels, 2):
        for delay, voltage in records[a][1].items():
            delta = voltage - records[b][1][delay]
            separation = abs(delta) - allowance[a] - allowance[b]
            if separation > 0:
                edge = (q[a], q[b]) if delta > 0 else (q[b], q[a])
                distance = separation / rate
                links[edge] = max(links.get(edge, distance), distance)
    if fixed:
        for name, (start, charge) in fixed.items():
            links[zero, o[name]], links[o[name], zero] = start, -start
            links[zero, q[name]], links[q[name], zero] = charge, -charge
    scale = lcm(*(w.denominator for w in links.values()))
    edges = {k: int(w * scale) for k, w in links.items()}

    def solve(weights):
        values, _, cycle = longest([(u, v, w) for (u, v), w in weights.items()], zero + 1)
        return values if cycle is None else None

    values = solve(edges)
    if values is None:
        return None
    low, high = min(values[q[name]] for name in train), max(values[q[name]] for name in train)
    if any(not low <= values[q[name]] <= high for name in test):
        if fixed:
            ordered = sorted(train, key=lambda name: fixed[name][1])
            pairs = [(ordered[0], ordered[-1])]
        else:
            pairs = permutations(train, 2)
        for a, b in pairs:
            support = [(q[a], q[name]) for name in test] + [(q[name], q[b]) for name in test]
            values = solve(edges | {key: max(edges.get(key, 0), 0) for key in support})
            if values is not None:
                break
        else:
            return None
    shift = values[zero] if fixed else min(values[o[name]] for name in train)
    return {name: {"offset_mAh": Q(values[o[name]] - shift, scale), "charge_mAh": Q(values[q[name]] - shift, scale)}
            for name in labels}


def minimum(fit, lower, maximum, resolution):
    witness = fit(lower)
    if witness is not None:
        return {"status": "feasible", "halfwidth_mV": [lower, lower], "lower_inclusive": True, "placements": witness}
    high = maximum
    witness = fit(high)
    if witness is None:
        return {"status": "excluded_at_maximum", "maximum_halfwidth_mV": high}
    while high - lower > resolution:
        mid = (lower + high) / 2
        current = fit(mid)
        if current is None:
            lower = mid
        else:
            high, witness = mid, current
    return {"status": "feasible", "halfwidth_mV": [lower, high], "lower_inclusive": False, "placements": witness}
