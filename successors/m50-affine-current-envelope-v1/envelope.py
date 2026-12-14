"""Exact continuous residual bounds for a nonincreasing current line."""

from fractions import Fraction as Q
from itertools import combinations


def pair_slopes(voltages, rates, pairs):
    return tuple((voltages[i] - voltages[j]) / (rates[j] - rates[i]) for i, j in pairs)


def deviations(voltages, rates, pairs, triples):
    up = tuple(voltages[j] - voltages[i] for i, j in pairs)
    signed = []
    for i, j, k in triples:
        interpolation = ((rates[k] - rates[j]) * voltages[i] + (rates[j] - rates[i]) * voltages[k]) / (rates[k] - rates[i])
        offset = voltages[j] - interpolation
        signed.extend((offset, -offset))
    return (*up, *signed)


def admitted_length(left, right, budget):
    lo, hi = Q(0), Q(1)
    for a, b in zip(left, right, strict=True):
        if a > budget and b > budget:
            return Q(0)
        if a > budget:
            lo = max(lo, (a - budget) / (a - b))
        elif b > budget:
            hi = min(hi, (budget - a) / (b - a))
    return max(0, hi - lo)


def corridor(lower, upper, widths, epsilon):
    return [max(0, *(s - w * epsilon for s, w in zip(lower, widths, strict=True))),
            min(s + w * epsilon for s, w in zip(upper, widths, strict=True))]


def summarize(points, rates, tolerances):
    pairs = tuple(combinations(range(len(rates)), 2))
    triples = tuple(combinations(range(len(rates)), 3))
    widths = tuple(2 / (rates[j] - rates[i]) for i, j in pairs)
    first_depth, first_volts = points[0]
    global_lower = global_upper = pair_slopes(first_volts, rates, pairs)
    variable = Q(-1)
    previous = None
    measure = dict.fromkeys(tolerances, Q(0))
    for q, v in points:
        slopes = pair_slopes(v, rates, pairs)
        global_lower = tuple(map(max, zip(slopes, global_lower, strict=True)))
        global_upper = tuple(map(min, zip(slopes, global_upper, strict=True)))
        values = deviations(v, rates, pairs, triples)
        residual = max(Q(0), *values) / 2
        if residual > variable:
            variable = residual
            critical = {"depth_Ah": q, "voltage_V": v, "effective_R_range_ohm": corridor(slopes, slopes, widths, residual)}
        if previous is not None:
            start, earlier = previous
            for name, limit in tolerances.items():
                measure[name] += (q - start) * admitted_length(earlier, values, 2 * limit)
        previous = q, values
    constant = max(0, *(-s / w for s, w in zip(global_upper, widths, strict=True)),
                   *((s - t) / (w + z) for s, w in zip(global_lower, widths, strict=True)
                     for t, z in zip(global_upper, widths, strict=True)))
    span = points[-1][0] - first_depth
    return {"knots": len(points), "common_Ah": span, "variable_R_minimum_error_V": variable,
            "constant_R_minimum_error_V": constant, "variable_R_binding": critical,
            "constant_R_range_ohm": corridor(global_lower, global_upper, widths, constant),
            "fraction_requiring_larger_error": {name: 1 - total / span for name, total in measure.items()}}
