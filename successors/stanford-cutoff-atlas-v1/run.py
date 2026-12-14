"""Capture or replay the continuous Stanford cutoff atlas."""

import argparse
from collections import defaultdict
import csv
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re

from atlas import observed_point, prefix, require, survey

HERE = Path(__file__).resolve().parent
PARENT = HERE.with_name('stanford-discharge-energy-v1')
FIRST = HERE.parents[1] / 'docs/results/2026/11-25/stanford-discharge-energy-first.json'
FILES = ('README.md', 'protocol.json', 'atlas.py', 'run.py', 'tests/test_atlas.py')
NAME = re.compile(r'(?P<model>LFP|NCA|NMC)_k(?P<cell>\d+)_(?P<rate>\d+)C_(?P<temp>\d+)degC\.xlsx')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(',', ':')) + '\n').encode()


def bind(plan):
    pin = PARENT / 'freeze.json'
    require(digest(pin) == plan['producer_freeze_sha256']
            and digest(FIRST) == plan['producer_result_sha256'], 'pinned first discharge result')
    manifest = load(pin)
    for name in ('step5.csv.gz', 'protocol.json', 'source-manifest.json'):
        require(digest(PARENT / name) == manifest['files_sha256'][name], f'unchanged producer source {name}')
    design, accepted = load(PARENT / 'protocol.json'), load(FIRST)
    require(design['source_doi'] == accepted['source_doi'] == plan['source_doi'], 'bound Stanford data release')
    return design, accepted


def read_traces():
    raw = defaultdict(list)
    with gzip.open(PARENT / 'step5.csv.gz', 'rt', encoding='ascii', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        require(next(reader) == ['workbook', 'step_s', 'voltage_v', 'current_a', 'surface_c'],
                'exact published derivative schema')
        for key, t, volts, current, _ in reader:
            raw[key].append((Q(t), Q(volts), -Q(current)))
    return raw


def validate_rows(samples, pfx, refs):
    for r in refs:
        status, stop_s, energy, lo, hi = observed_point(samples, pfx, Q(str(r['cutoff_v'])))
        require(status == r['status'] and r['valid_for_ranking'] and len(samples) == r['samples'],
                'identical discharged-cohort row and status')
        for val, field in ((stop_s, 'stop_or_last_s_from_first_sample'), (energy, 'energy_wh'),
                           (lo, 'energy_lower_wh'), (hi, 'energy_upper_wh')):
            require(abs(val - Q(str(r[field]))) <= Q('1e-9' if 'sample' in field else '1e-10'),
                    'exact decimal integral agrees with original cutoff record')


def locate(report, value):
    for span in report['spans']:
        if span['start_V'] <= value < span['end_V'] or span['includes_end'] and value == span['end_V']:
            return span['status']
    raise ValueError('missing cutoff state')


def independent_bounds(trace, pfx, h, delta):
    def scan(cutoff):
        return next((i for i, (_, v, _) in enumerate(trace) if v <= cutoff), None)
    early, late = scan(h + delta), scan(h - delta)
    low = pfx.specific[max(early - 1, 0)] if early is not None else pfx.specific[-1]
    high = pfx.specific[late] if late is not None else None
    require((early, late) == (pfx.stop_index(h + delta), pfx.stop_index(h - delta)),
            'uncached earliest crossing probes')
    return low, high


def audit_probes(cohorts, pair_reports, start, stop, radius, margin):
    from atlas import compare
    from statistics import median

    decisions = 0
    for n in range(11):
        v = start + n * (stop - start) / 10
        groups = {}
        for model, cases in cohorts.items():
            brackets = [independent_bounds(trace, pfx, v, radius) for trace, pfx in cases]
            low, high = zip(*brackets, strict=True)
            groups[model] = None if None in high else (
                min(low), max(high), median(low), median(high),
            )
        for label, record in pair_reports.items():
            a, b = label.split('~')
            values = compare(groups[a], groups[b], (a, b), margin)
            require(tuple(locate(record, v)[k] for k in ('all_cells', 'medians', 'all_cells_above_relative_margin'))
                    == values, 'direct scan agrees with published interval state')
            decisions += 1
    return decisions


def study(plan, design, accepted, pin):
    traces = read_traces()
    refs = defaultdict(list)
    for r in accepted['rows']:
        refs[r['workbook']].append(r)
    require(set(traces) == set(refs) and len(traces) == accepted['workbooks'] == 72
            and sum(map(len, traces.values())) == accepted['samples'], 'same raw roster and observations')
    cohorts = defaultdict(lambda: defaultdict(list))
    cells = defaultdict(set)
    for name, points in sorted(traces.items()):
        m = NAME.fullmatch(name)
        require(m is not None and len(points) > 1 and points[0][0] >= 0, 'recognized step-5 file')
        model, cell, rate, temperature = m.groups()
        spec = design['models'][model]
        energies = prefix(points, Q(str(spec['listed_mass_kg'])))
        rated = int(rate) * Q(str(spec['nominal_ah']))
        require(energies.maximum_step <= Q(str(design['maximum_check_gap_s']))
                and abs(energies.mean_current / rated - 1) <= Q(str(design['maximum_mean_current_deviation_fraction'])),
                'unchanged trace eligibility rules')
        validate_rows(points, energies, refs[name])
        condition = (int(temperature), int(rate))
        cohorts[condition][model].append((points, energies))
        cells[condition + (model,)].add(int(cell))
    require(all(cells[t, r, m] == set(design['cells']) for t, r, m in
                product(design['ambient_c'], design['label_rates_c'], design['models'])),
            'all six specimens per declared comparison group')
    start, stop = map(Q, plan['interval_V'])
    margin = Q(plan['relative_margin'])
    output = {}
    count = probes = 0
    for (temp, rate), cohort in sorted(cohorts.items()):
        condition = f'{temp}C_{rate}rate'
        entries = {}
        models = {m: [p for _, p in cases] for m, cases in cohort.items()}
        for radius in map(Q, plan['nominal_threshold_radius_V']):
            report, segments = survey(models, start, stop, radius, margin)
            if radius == 0:
                for point in accepted['comparisons']:
                    if (temp, rate) != (point['ambient_c'], point['label_rate_c']):
                        continue
                    v = Q(str(point['cutoff_v']))
                    certified = set()
                    for label, row in report.items():
                        pair = label.split('~')
                        winner = locate(row, v)['all_cells']
                        if winner in pair:
                            certified.add((winner, next(name for name in pair if name != winner)))
                    require(certified == {tuple(pair) for pair in point['robust_pairs']},
                            'all-cell pairs match the three original diagnostic voltages')
            probes += audit_probes(cohort, report, start, stop, radius, margin)
            count += segments
            entries[str(radius)] = {'elementary_open_intervals': segments, 'pairs': report}
        output[condition] = entries
    checks = {'workbooks': len(traces), 'exact_prefix_intervals': accepted['samples'] - len(traces),
              'parent_cutoff_rows': len(accepted['rows']), 'elementary_open_intervals': count,
              'independent_first_crossing_pair_probes': probes}
    return {'version': plan['version'], 'status': 'PASS', 'freeze_sha256': pin,
            'comparisons': output, 'checks': checks}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action', choices=('freeze', 'capture', 'replay'))
    cli.add_argument('--freeze-sha256')
    args = cli.parse_args()
    plan = load(HERE / 'protocol.json')
    parent, accepted = bind(plan)
    frozen, results = HERE / 'freeze.json', HERE / 'results'
    stamp = {'version': plan['version'], 'before_first_continuous_comparison': True,
             'files_sha256': {f: digest(HERE / f) for f in FILES}}
    if args.action == 'freeze':
        require(not results.exists(), 'freeze precedes analysis')
        with frozen.open('xb') as f:
            f.write(encoded(stamp))
        print(digest(frozen))
        return
    pin = args.freeze_sha256
    require(digest(frozen) == pin and load(frozen) == stamp, 'externally pinned atlas')
    capture = args.action == 'capture'
    if capture:
        results.mkdir()

    def retain(name, value):
        dst = results / f'{name}.json'
        data = encoded(value)
        if capture:
            with dst.open('xb') as f:
                f.write(data)
        else:
            require(dst.read_bytes() == data, f'byte-identical replay {name}')

    retain('first-attempt', {'freeze_sha256': pin, 'exclusive': True})
    out = study(plan, parent, accepted, pin)
    retain('study', out)
    print(json.dumps({'status': 'PASS', 'checks': out['checks'], 'study_sha256': digest(results / 'study.json')}))


if __name__ == '__main__':
    main()
