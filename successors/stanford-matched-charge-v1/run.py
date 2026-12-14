"""Compare the same archived cell at matched extracted charge."""

import argparse
from collections import defaultdict
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as Q
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from charge import SCALE, decompose, reconstruct, require

HERE = Path(__file__).resolve().parent
ATLAS = HERE.with_name('stanford-cutoff-atlas-v1')
SOURCE = HERE.with_name('stanford-discharge-energy-v1')
FIRST = HERE.parents[1] / 'docs/results/2026/11-25/stanford-discharge-energy-first.json'
FILES = ('README.md', 'protocol.json', 'charge.py', 'run.py', 'tests/test_charge.py')
ROLES = {
    'cool_1C': ((25, 1), (5, 1)),
    'cool_3C': ((25, 3), (5, 3)),
    'increase_rate_5C': ((5, 1), (5, 3)),
    'increase_rate_25C': ((25, 1), (25, 3)),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(',', ':')) + '\n').encode()


def bind(plan):
    manifest = ATLAS / 'freeze.json'
    result = ATLAS / 'results/study.json'
    require(digest(manifest) == plan['atlas_freeze_sha256']
            and digest(result) == plan['atlas_result_sha256'], 'exact accepted cutoff atlas')
    atlas_protocol = ATLAS / 'protocol.json'
    require(digest(atlas_protocol) == load(manifest)['files_sha256']['protocol.json'],
            'unchanged cutoff method')
    atlas = load(atlas_protocol)
    pin = SOURCE / 'freeze.json'
    require(digest(pin) == atlas['producer_freeze_sha256']
            and digest(FIRST) == atlas['producer_result_sha256'], 'retained first energy result')
    producer = load(pin)['files_sha256']
    for f in ('protocol.json', 'source-manifest.json', 'step5.csv.gz'):
        require(digest(SOURCE / f) == producer[f], f'frozen source {f}')
    inherited = load(FIRST)
    settings = load(SOURCE / 'protocol.json')
    require(inherited['source_doi'] == settings['source_doi'] == plan['source_doi'] == atlas['source_doi'],
            'exact data version')
    return inherited, settings


def ticks(x):
    value = Decimal(x) * SCALE
    require(int(value) == value, 'exact base-ten source ticks')
    return int(value)


def read_traces():
    result = defaultdict(list)
    with localcontext() as precision:
        precision.prec = 64
        with gzip.open(SOURCE / 'step5.csv.gz', 'rt', encoding='ascii', newline='') as stream:
            reader = csv.reader(stream, strict=True)
            require(next(reader) == ['workbook', 'step_s', 'voltage_v', 'current_a', 'surface_c'],
                    'retained terminal data schema')
            for name, t, v, i, _ in reader:
                result[name].append((ticks(t), ticks(v), -ticks(i)))
    return result


def key(row):
    return row['model'], row['cell'], row['ambient_c'], row['label_rate_c']


def paired_record(reference, stressed, cutoff, delta, bits):
    if delta is None:
        r, s = reference.stop(cutoff), stressed.stop(cutoff)
        if r is None or s is None:
            return {'status': 'censored'}
        a = ((r[0],) * 2, (r[1],) * 2)
        b = ((s[0],) * 2, (s[1],) * 2)
    else:
        a, b = reference.stop_bounds(cutoff, delta), stressed.stop_bounds(cutoff, delta)
        if a is None or b is None:
            return {'status': 'censored'}
    result = decompose(reference, stressed, a[0], b[0], a[1], b[1], bits)
    if delta is None:
        lo, hi = result['voltage_contribution_Wh']
        require(hi - lo < Q('1e-10'), 'tight nominal charge inversion')
    return {'status': 'bounded', 'reference_stop_Ah': a[0], 'stressed_stop_Ah': b[0],
            'reference_stop_Wh': a[1], 'stressed_stop_Wh': b[1], **result}


def summarize(records):
    columns = ('energy_loss_Wh', 'voltage_contribution_Wh', 'charge_reach_contribution_Wh')
    aggregates = {}
    for name in ('all', 'cooling', 'rate_increase', *[f'{m}/{r}' for m, r in product(('LFP', 'NCA', 'NMC'), ROLES)]):
        chosen = [row for row in records if name == 'all'
                  or name == 'cooling' and row['role'].startswith('cool')
                  or name == 'rate_increase' and row['role'].startswith('increase_rate')
                  or name == row['model'] + '/' + row['role']]
        bounded = [r for r in chosen if r['status'] == 'bounded']
        counts = {
            'pairs': len(chosen), 'censored': len(chosen) - len(bounded),
            'positive_loss': sum(r['loss_certified'] for r in bounded),
            'charge_dominates_with_positive_loss': sum(r['charge_dominance_certified'] for r in bounded),
            'voltage_dominates_with_positive_loss': sum(
                r['loss_certified'] and r['voltage_contribution_Wh'][0] > r['charge_reach_contribution_Wh'][1]
                for r in bounded),
        }
        require(bool(chosen), 'registered comparison group')
        means = {f'mean_{k}': [sum(r[k][i] for r in bounded) / len(bounded) for i in range(2)]
                 for k in columns} if len(chosen) == len(bounded) else {}
        aggregates[name] = counts | means
    return aggregates


def study(plan, first, design, pin):
    raw = read_traces()
    expected = {r['workbook'] for r in first['rows']}
    require(set(raw) == expected and len(raw) == 72 and sum(map(len, raw.values())) == first['samples'],
            'same 72 original discharge records')
    fitted = {name: reconstruct(points) for name, points in raw.items()}
    traces = {}
    for reference in first['rows']:
        name = reference['workbook']
        require(reference['valid_for_ranking'] and key(reference) in product(
            design['models'], design['cells'], design['ambient_c'], design['label_rates_c']),
            'same admitted specimen labels and operating conditions')
        trace = fitted[name]
        cutoff = ticks(str(reference['cutoff_v']))
        idx = trace.endpoint(cutoff)
        status = 'right_censored' if idx is None else 'at_start' if idx == 0 else 'bracketed'
        require(status == reference['status'] and reference['samples'] == len(trace.points), 'first cutoff status')
        measure = trace.stop(cutoff)
        require(measure is not None and abs(measure[1] - Q(str(reference['energy_wh']))) < Q('1e-10'),
                'same energy as inherited first-discharge record')
        traces[key(reference)] = trace
    require(len(traces) == 72, 'no duplicated specimen-condition combination')
    result = {}
    for cutoff in plan['nominal_cutoffs_V']:
        voltage = ticks(cutoff)
        modes = {}
        for label, shift in [('nominal', None), *[(f'offset_{v}V', ticks(v)) for v in plan['cutoff_sensitivity_radii_V']]]:
            records = []
            for model, cell, role in product(sorted(design['models']), design['cells'], ROLES):
                a, b = ROLES[role]
                left, right = traces[(model, cell, *a)], traces[(model, cell, *b)]
                res = paired_record(left, right, voltage, shift, plan['time_bisection_bits'])
                records.append({'model': model, 'cell': cell, 'role': role, **res})
            require(len(records) == 72, 'full within-cell comparison matrix')
            modes[label] = {'summary': summarize(records), 'pairs': records}
        result[cutoff] = modes
    return {'status': 'PASS', 'version': plan['version'], 'freeze_sha256': pin,
            'checks': {'discharges': len(traces), 'source_samples': first['samples'],
                       'original_energy_rows': len(first['rows']), 'paired_comparisons': 72 * len(result),
                       'retained_cutoff_and_sensitivity_cases': 72 * sum(map(len, result.values()))},
            'cutoffs_V': result}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action', choices=('freeze', 'capture', 'replay'))
    cli.add_argument('--freeze-sha256')
    args = cli.parse_args()
    plan = load(HERE / 'protocol.json')
    first, design = bind(plan)
    freeze, out = HERE / 'freeze.json', HERE / 'results'
    stamp = {'version': plan['version'], 'before_first_paired_decomposition': True,
             'files_sha256': {f: digest(HERE / f) for f in FILES}}
    if args.action == 'freeze':
        require(not out.exists(), 'freeze before the first comparison')
        with freeze.open('xb') as f:
            f.write(encoded(stamp))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == stamp, 'externally pinned paired decomposition')
    capture = args.action == 'capture'
    if capture:
        out.mkdir()

    def retain(name, value):
        dest = out / f'{name}.json'
        body = encoded(value)
        if capture:
            with dest.open('xb') as f:
                f.write(body)
        else:
            require(dest.read_bytes() == body, f'byte-identical replay {name}')

    retain('first-attempt', {'freeze_sha256': pin, 'exclusive': True})
    result = study(plan, first, design, pin)
    retain('study', result)
    print(json.dumps({'status': result['status'], 'checks': result['checks'], 'study_sha256': digest(out / 'study.json')}))


if __name__ == '__main__':
    main()
