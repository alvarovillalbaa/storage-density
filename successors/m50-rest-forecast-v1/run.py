"""Capture or replay the whole-cell holdout rest forecasts."""

import argparse
from bisect import bisect_right
from collections import Counter
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import runpy
from statistics import mean
import sys

from forecast import Point, decimal, predictions, select_donor_scales

HERE = Path(__file__).resolve().parent
RECOVERY = HERE.with_name('m50-energy-recovery-v1')
LAB = HERE.with_name('m50-lab-transfer-v1')
FILES = ('README.md', 'forecast.py', 'protocol.json', 'run.py', 'tests/test_forecast.py')


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encoded(data):
    return (json.dumps(data, default=str, sort_keys=True, indent=2) + '\n').encode()


def parent_bindings(plan):
    context = {}
    for folder, needed in (
        (RECOVERY, ('run.py', 'meter.py', 'protocol.json')),
        (LAB, ('protocol.json', 'source-manifest.json', 'chen.py')),
    ):
        expected = plan['producer_pins'][folder.name]
        frozen, study = folder / 'freeze.json', folder / 'results/study.json'
        require(digest(frozen) == expected['freeze'] and digest(study) == expected['study'],
                f'accepted {folder.name} producers')
        manifest = load(frozen)
        for name in needed:
            require(digest(folder / name) == manifest['files_sha256'][name],
                    f'frozen producer file {folder.name}/{name}')
        context[folder.name] = load(study)
    return context


def select(points, target, gap, causal):
    times = [p.time for p in points]
    i = bisect_right(times, target) - 1
    require(i >= 0 and target - times[i] <= gap, 'recent observed lower bracket')
    left = points[i]
    if causal or left.time == target:
        return left
    require(i + 1 < len(points) and points[i + 1].time - left.time <= gap,
            'bounded reference interpolation bracket')
    right = points[i + 1]
    fraction = (target - left.time) / (right.time - left.time)
    return Point(Q(target), *(a + fraction * (b - a) for a, b in zip(left[1:], right[1:], strict=True)))


def points_for_rest(rows, gap):
    by_time = {}
    for sample in rows:
        by_time[sample.step_s] = Point(sample.step_s, sample.volts, sample.cell_c, sample.chamber_c)
    points = tuple(by_time.values())
    require(all(0 < b.time - a.time <= gap for a, b in zip(points, points[1:])),
            'complete nominal rest clock, duplicate ticks collapsed in publisher order')
    return points, len(rows) - len(points)


def read_rests(plan, parents):
    source = load(LAB / 'source-manifest.json')
    recovery_protocol = load(RECOVERY / 'protocol.json')
    require(source['doi'] == plan['dataset_doi'] == recovery_protocol['dataset_doi']
            and source['license'] == 'CC BY 4.0', 'pinned licensed dataset')
    sys.path.insert(0, str(RECOVERY))
    recovery = runpy.run_path(str(RECOVERY / 'run.py'))
    header = runpy.run_path(str(LAB / 'chen.py'))['HEADER']
    original = {(row['cell'], row['discharge_step']): row for row in parents[RECOVERY.name]['cycles']}
    records = []
    for spec in source['files']:
        cell = Path(spec['filename']).stem.removeprefix('LGM50_cell')
        phases = recovery['records'](spec, header)
        for step in plan['discharge_steps']:
            parent = original[cell, step]
            rows = phases[step + 1]
            recovered = recovery['rest'](rows, recovery_protocol['metrology'])
            require(recovered == {k: Q(v) for k, v in parent['rest_after_discharge'].items()},
                    'same recorded terminal state as recovery study')
            gap = plan['max_sample_gap_s']
            points, duplicate_ticks = points_for_rest(rows, gap)
            prefix = tuple(select(points, t, gap, causal=True) for t in plan['prefix_targets_s'])
            require(all(a.time < b.time for a, b in zip(prefix, prefix[1:]))
                    and prefix[-1].time <= plan['prefix_targets_s'][-1], 'strictly causal distinct prefix')
            reference = tuple(select(points, t, gap, causal=False) for t in plan['forecast_targets_s'])
            records.append({
                'cell': cell, 'discharge_step': step, 'current_A': Q(parent['current_A']),
                'parent_return_status': parent['status'], 'prefix': prefix, 'reference': reference,
                'rest_samples': len(rows), 'equal_clock_rows_collapsed': duplicate_ticks,
            })
    keys = [(r['cell'], r['discharge_step']) for r in records]
    require(keys == [(cell, step) for cell in plan['cell_ids'] for step in plan['discharge_steps']]
            and set(keys) == original.keys(), 'complete paired source population')
    return records


def evaluate_cell(targets, donors, plan):
    require({r['cell'] for r in targets}.isdisjoint(r['cell'] for r in donors)
            and len({r['cell'] for r in targets}) == 1
            and len({r['cell'] for r in donors}) == 2, 'fully disjoint donor cells')
    grid, horizons = plan['tau_grid_s'], plan['forecast_targets_s']
    scales = select_donor_scales(donors, grid, horizons)
    return scales, [predictions(r['prefix'], r['current_A'], donors, scales, grid, horizons) for r in targets]


def compact(x):
    return str(x.quantize(Decimal('1e-12')))


def pack_trace(values):
    return [p._asdict() for p in values]


def summarize(scored, plan):
    card = {}
    limit = Decimal(plan['diagnostic_absolute_error_V'])
    for grouping in ('all', 'cell', 'current_A'):
        labels = ['all'] if grouping == 'all' else sorted({r[grouping] for r in scored})
        card[grouping] = {}
        for label in labels:
            group = [r for r in scored if grouping == 'all' or r[grouping] == label]
            card[grouping][str(label)] = {
                name: {
                    str(t): {
                        'MAE_V': compact(mean(abs(e) for e in errors)),
                        'bias_V': compact(mean(errors)),
                        'worst_absolute_error_V': compact(max(abs(e) for e in errors)),
                        'within_5mV': sum(abs(e) <= limit for e in errors),
                        'n': len(errors),
                    }
                    for t, errors in (
                        (t, [r['arms'][name]['errors'][i] for r in group])
                        for i, t in enumerate(plan['forecast_targets_s'])
                    )
                }
                for name in plan['arms']
            }
    return card


def study(plan, pin, parents):
    records = read_rests(plan, parents)
    folds, scored = {}, []
    for cell in plan['cell_ids']:
        targets = [r for r in records if r['cell'] == cell]
        donors = [r for r in records if r['cell'] != cell]
        scales, predicted = evaluate_cell(targets, donors, plan)
        folds[cell] = {'donor_cells': sorted({r['cell'] for r in donors}), 'donor_tau_s': scales}
        for row, forecasts in zip(targets, predicted, strict=True):
            require(set(forecasts) == set(plan['arms']), 'all registered model arms')
            item = {**row, 'prefix': pack_trace(row['prefix']), 'reference': pack_trace(row['reference'])}
            start = row['prefix'][-1]
            at_60, at_120 = row['reference'][-2:]
            item['anchor_to_120min_delta_V'] = at_120.voltage - start.voltage
            item['anchor_to_120min_cell_delta_C'] = at_120.cell_temperature - start.cell_temperature
            item['final_hour_delta_V'] = at_120.voltage - at_60.voltage
            item['arms'] = {}
            for name, (tau, values) in forecasts.items():
                errors = [y - decimal(p.voltage) for y, p in zip(values, row['reference'], strict=True)]
                item['arms'][name] = {'tau_s': tau, 'forecast_V': list(map(compact, values)), 'errors': errors}
            scored.append(item)
    stats = summarize(scored, plan)
    for record in scored:
        for arm in record['arms'].values():
            arm['signed_error_V'] = list(map(compact, arm.pop('errors')))
    return {
        'status': 'PASS', 'version': plan['version'], 'freeze_sha256': pin,
        'forecast_targets_s': plan['forecast_targets_s'], 'folds': folds, 'data': scored,
        'summary': stats, 'counts': {
            'rests': len(scored), 'samples': sum(r['rest_samples'] for r in scored),
            'equal_clock_rows_collapsed': sum(r['equal_clock_rows_collapsed'] for r in scored),
            'distinct_horizon_targets': len(scored) * len(plan['forecast_targets_s']),
            'paired_forecasts': len(scored) * len(plan['forecast_targets_s']) * len(plan['arms']),
            'recharge_status': dict(Counter(r['parent_return_status'] for r in scored)),
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('freeze', 'capture', 'replay'))
    parser.add_argument('--freeze-sha256')
    args = parser.parse_args()
    plan = load(HERE / 'protocol.json')
    parents = parent_bindings(plan)
    freeze = HERE / 'freeze.json'
    out = HERE / 'results'
    design = {'version': plan['version'], 'before_scoring': True,
              'files_sha256': {name: digest(HERE / name) for name in FILES}}
    if args.action == 'freeze':
        require(not out.exists(), 'freeze before scoring')
        with freeze.open('xb') as stream:
            stream.write(encoded(design))
        print(digest(freeze))
        return
    pin = args.freeze_sha256
    require(digest(freeze) == pin and load(freeze) == design, 'pinned rest forecast design')
    capture = args.action == 'capture'
    if capture:
        out.mkdir()

    def retain(name, payload):
        target = out / f'{name}.json'
        body = encoded(payload)
        if capture:
            with target.open('xb') as stream:
                stream.write(body)
        else:
            require(target.read_bytes() == body, f'exact replay {name}')

    retain('first-attempt', {'freeze_sha256': pin, 'exclusive': True})
    with localcontext() as precision:
        precision.prec = 60
        payload = study(plan, pin, parents)
    retain('study', payload)
    print(json.dumps({'status': 'PASS', 'counts': payload['counts'], 'study_sha256': digest(out / 'study.json')}))


if __name__ == '__main__':
    main()
