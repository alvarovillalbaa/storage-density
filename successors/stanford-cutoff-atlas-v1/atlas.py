"""Exact running-minimum first-stop brackets and pairwise cutoff partitions."""

from bisect import bisect_right
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations, pairwise
from statistics import median
from typing import NamedTuple


def require(condition, label):
    if not condition:
        raise ValueError(label)


def interval(h, v0, i0, v1, i1):
    return h * (2 * v0 * i0 + v0 * i1 + v1 * i0 + 2 * v1 * i1) / 21600


class Prefix(NamedTuple):
    levels: tuple
    indices: tuple
    energy: list
    specific: list
    maximum_step: Q
    mean_current: Q

    def stop_index(self, cutoff):
        index = bisect_right(self.levels, cutoff) - 1
        return None if index == -1 else self.indices[index]

    def bracket(self, cutoff):
        i = self.stop_index(cutoff)
        if i is None:
            return self.specific[-1], None
        return self.specific[max(0, i - 1)], self.specific[i]


def prefix(trace, mass):
    levels = [trace[0][1]]
    indices = [0]
    energy = [Q(0)]
    charge = largest = Q(0)
    for n, (a, b) in enumerate(pairwise(trace), 1):
        t0, v0, i0 = a
        t1, v1, i1 = b
        h = t1 - t0
        require(h > 0 and min(v0, v1, i0, i1) > 0, 'positive clock and discharge power')
        e = interval(h, v0, i0, v1, i1)
        midpoint = (v0 + v1) * (i0 + i1) / 4
        require(e == h * (v0 * i0 + 4 * midpoint + v1 * i1) / 21600,
                'independent Simpson reconstruction')
        energy.append(energy[-1] + e)
        largest = max(largest, h)
        charge += h * (i0 + i1) / 2
        if v1 < levels[-1]:
            levels.append(v1)
            indices.append(n)
    return Prefix(tuple(reversed(levels)), tuple(reversed(indices)), energy, [e / mass for e in energy],
                  largest, charge / (trace[-1][0] - trace[0][0]))


def observed_point(trace, pfx, cutoff):
    i = pfx.stop_index(cutoff)
    if i is None:
        return 'right_censored', trace[-1][0] - trace[0][0], pfx.energy[-1], pfx.energy[-1], None
    if i == 0:
        return 'at_start', Q(0), Q(0), Q(0), Q(0)
    t0, v0, i0 = trace[i - 1]
    t1, v1, i1 = trace[i]
    part = (v0 - cutoff) / (v0 - v1)
    clipped = part * (t1 - t0)
    crossing = pfx.energy[i - 1] + interval(clipped, v0, i0, cutoff, i0 + part * (i1 - i0))
    return 'bracketed', t0 - trace[0][0] + clipped, crossing, pfx.energy[i - 1], pfx.energy[i]


def group(pfx_records, v, radius):
    earlier, later = v + radius, v - radius
    low = [pfx.bracket(earlier)[0] for pfx in pfx_records]
    high = [pfx.bracket(later)[1] for pfx in pfx_records]
    if None in high:
        return None
    require(all(a <= b for a, b in zip(low, high, strict=True)), 'monotone crossing brackets')
    return min(low), max(high), median(low), median(high)


def compare(a, b, names, relative_margin):
    if a is None or b is None:
        return 'censored', 'censored', 'censored'
    x, y = names

    def order(lo_a, hi_a, lo_b, hi_b, factor):
        if lo_a > factor * hi_b:
            return x
        if lo_b > factor * hi_a:
            return y
        return 'tie' if lo_a == hi_a == lo_b == hi_b else 'unresolved'

    return (order(*a[:2], *b[:2], 1), order(*a[2:], *b[2:], 1),
            order(*a[:2], *b[:2], relative_margin))


def survey(models, start, stop, radius, margin):
    cuts = sorted({start, stop, *(k + signed
                                 for cohort in models.values() for pfx in cohort
                                 for k in pfx.levels for signed in (-radius, radius)
                                 if start < k + signed < stop)})
    pairs = tuple(combinations(sorted(models), 2))
    keys = ('all_cells', 'medians', 'all_cells_above_relative_margin')
    records = {pair: [] for pair in pairs}
    for left, right in [*pairwise(cuts), (stop, stop)]:
        bounds = {m: group(samples, left, radius) for m, samples in models.items()}
        for pair in pairs:
            a, b = pair
            state = compare(bounds[a], bounds[b], pair, margin)
            previous = records[pair]
            if previous and previous[-1]['state'] == state:
                previous[-1]['end_V'] = right
                previous[-1]['includes_end'] = left == stop
            else:
                previous.append({'start_V': left, 'end_V': right, 'includes_end': left == stop, 'state': state})
    result = {}
    for pair, spans in records.items():
        require(spans[0]['start_V'] == start and spans[-1]['end_V'] == stop
                and spans[-1]['includes_end'] and
                all(a['end_V'] == b['start_V'] and not a['includes_end'] for a, b in pairwise(spans)),
                'complete disjoint closed-domain atlas')
        widths = {k: defaultdict(Q) for k in keys}
        for row in spans:
            row['status'] = dict(zip(keys, row.pop('state'), strict=True))
            for k, outcome in row['status'].items():
                widths[k][outcome] += row['end_V'] - row['start_V']
        require(all(sum(table.values()) == stop - start for table in widths.values()), 'complete widths')
        result['~'.join(pair)] = {'spans': spans, 'status_width_V': widths}
    return result, len(cuts) - 1
