"""Independently verify all atlas states using integer-scaled source readings."""

from bisect import bisect_right
from collections import defaultdict
import csv
from decimal import Decimal
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import combinations, pairwise
import json
from math import lcm
from pathlib import Path


HERE = Path(__file__).resolve().parent
SOURCE = HERE.with_name('stanford-discharge-energy-v1')
TICKS = 10**24
EXPECTED = '9e9bcf8584b1960777b18f2c57d69aaabba8edbe6b4dda56f1e50f8cac24e401'


def checked_json(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f'Unexpected digest for {path}')
    return json.loads(data)


def ticks(value):
    scaled = value * TICKS
    if scaled != int(scaled):
        raise ValueError('Source decimal exceeds the audit tick precision')
    return int(scaled)


def read_projection():
    plan = json.loads((HERE / 'protocol.json').read_bytes())
    parent = checked_json(SOURCE / 'freeze.json', plan['producer_freeze_sha256'])['files_sha256']
    spec = checked_json(SOURCE / 'protocol.json', parent['protocol.json'])
    path = SOURCE / 'step5.csv.gz'
    if sha256(path.read_bytes()).hexdigest() != parent[path.name]:
        raise ValueError('Unexpected discharge projection')
    traces = defaultdict(list)
    with gzip.open(path, 'rt', encoding='ascii', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader) != ['workbook', 'step_s', 'voltage_v', 'current_a', 'surface_c']:
            raise ValueError('Unexpected discharge projection fields')
        for name, t, v, i, _ in reader:
            traces[name].append((ticks(Decimal(t)), ticks(Decimal(v)), -ticks(Decimal(i))))
    masses = {name: int(Decimal(str(info['listed_mass_kg'])) * 1000000)
              for name, info in spec['models'].items()}
    return traces, masses


def independent_prefix(traces, masses):
    groups = defaultdict(lambda: defaultdict(list))
    common_mass = lcm(*masses.values())
    for name, trace in traces.items():
        model, _, rate, temperature = name.split('_')
        condition = f'{int(temperature[:2])}C_{rate[0]}rate'
        minima, brackets, total = [trace[0][1]], [(0, 0)], 0
        factor = common_mass // masses[model]
        # Store Simpson's numerator. Every record shares the same denominator.
        for (t0, v0, i0), (t1, v1, i1) in pairwise(trace):
            increment = (t1 - t0) * (v0 * i0 + (v0 + v1) * (i0 + i1) + v1 * i1) * factor
            if v1 < minima[-1]:
                minima.append(v1)
                brackets.append((total, total + increment))
            total += increment
        groups[condition][model].append((minima[::-1], brackets[::-1], total))
    return groups


def endpoints(cells, high, low):
    lower, upper = [], []
    for minima, values, last in cells:
        a, b = bisect_right(minima, high) - 1, bisect_right(minima, low) - 1
        lower.append(last if a < 0 else values[a][0])
        if b < 0:
            return None
        upper.append(values[b][1])
    lo, hi = sorted(lower), sorted(upper)
    return (lo[0], hi[-1]), (lo[2] + lo[3], hi[2] + hi[3])


def winner(a, b, names, multiplier=(1, 1)):
    num, denominator = multiplier
    if a[0] * denominator > b[1] * num:
        return names[0]
    if b[0] * denominator > a[1] * num:
        return names[1]
    return 'tie' if a[0] == a[1] == b[0] == b[1] else 'unresolved'


def verify():
    result = checked_json(HERE / 'results/study.json', EXPECTED)
    sources = independent_prefix(*read_projection())
    verified = intervals = 0
    floor, ceiling = ticks(Fraction('2.7')), ticks(Fraction('3.2'))
    for condition, models in sources.items():
        for radius, frame in result['comparisons'][condition].items():
            shift = ticks(Fraction(radius))
            cuts = {floor, ceiling}
            for cohort in models.values():
                for minima, _, _ in cohort:
                    for v in minima:
                        cuts.update(k for k in (v - shift, v + shift) if floor < k < ceiling)
            if len(cuts) - 1 != frame['elementary_open_intervals']:
                raise ValueError('Incorrect elementary partition size')
            intervals += len(cuts) - 1
            atlas = {key: ([ticks(Fraction(s['start_V'])) for s in row['spans']],
                           [s['status'] for s in row['spans']]) for key, row in frame['pairs'].items()}
            for v in sorted(cuts):
                summary = {m: endpoints(rows, v + shift, v - shift) for m, rows in models.items()}
                for a, b in combinations(sorted(models), 2):
                    left, right = summary[a], summary[b]
                    expected = {
                        'all_cells': winner(left[0], right[0], (a, b)),
                        'medians': winner(left[1], right[1], (a, b)),
                        'all_cells_above_relative_margin': winner(left[0], right[0], (a, b), (11, 10)),
                    } if left is not None and right is not None else dict.fromkeys(
                        ('all_cells', 'medians', 'all_cells_above_relative_margin'), 'censored')
                    boundaries, states = atlas[f'{a}~{b}']
                    if expected != states[bisect_right(boundaries, v) - 1]:
                        raise ValueError(f'Atlas status differs at {condition}, radius {radius}, cutoff ticks {v}')
                    verified += 1
    if (intervals, verified) != (333170, 999546):
        raise ValueError('Incomplete integer coverage')
    return {'intervals': intervals, 'pairwise_states': verified, 'study_sha256': EXPECTED}


if __name__ == '__main__':
    print(json.dumps(verify(), sort_keys=True))
