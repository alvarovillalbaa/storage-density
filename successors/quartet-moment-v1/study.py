"""Complete registered candidate table and exact local closure decisions."""
import argparse
from collections import Counter
from fractions import Fraction as F
import gzip
import hashlib
import time
import model
import record

HEADER = b'trace,window,stride,start,refutation_mask\n'


def run(pin):
    protocol = record.checked(pin)
    began = time.monotonic()
    inp = record.load(record.HERE / 'inputs.json')
    scale = inp['integer_voltage_scale_per_V']
    budgets = [F(v) * scale for v in inp['uniform_error_budgets_V']]
    assert all(e.denominator == 1 for e in budgets)
    budgets = [int(e) for e in budgets]
    traces = record.sources()
    parent = record.shape()
    old = {r['fit_id']: F(r['minimum_uniform_error_V']) for r in parent['window_fits']}
    groups, screens, metadata = [], [], []
    table = bytearray(HEADER)
    for ti, t in enumerate(traces):
        metadata.append({k: v for k, v in t.items() if k not in ['times', 'voltages']})
        sign = 1 if t['conditioning'] == 'charge' else -1
        scaled = [sign * v * scale for v in t['voltages']]
        assert all(v.denominator == 1 for v in scaled)
        values, times = list(map(int, scaled)), t['times']
        for wi, w in enumerate(inp['windows']):
            total_refuted = [0] * len(budgets)
            window_eligible = 0
            for stride in inp['source_index_strides']:
                g = {'trace': ti, 'window': wi, 'stride': stride, 'candidates': 0, 'clock_excluded': 0,
                     'eligible': 0, 'refuted': [0] * len(budgets), 'first_refuted_start': [None] * len(budgets)}
                for i in range(w['first_source_index'], len(times) - 3 * stride):
                    g['candidates'] += 1
                    indices = [i + j * stride for j in range(4)]
                    steps = [times[b] - times[a] for a, b in zip(indices, indices[1:])]
                    mask = -1
                    if steps[0] == steps[1] == steps[2]:
                        g['eligible'] += 1
                        y = tuple(values[j] for j in indices)
                        answers = [model.feasible(y, e) for e in budgets]
                        assert answers == sorted(answers), 'budget nesting'
                        mask = sum((not answer) << j for j, answer in enumerate(answers))
                        for j, answer in enumerate(answers):
                            if not answer:
                                g['refuted'][j] += 1
                                if g['first_refuted_start'][j] is None:
                                    g['first_refuted_start'][j] = i
                    else:
                        g['clock_excluded'] += 1
                    table.extend(f'{ti},{wi},{stride},{i},{mask}\n'.encode())
                assert g['eligible'] + g['clock_excluded'] == g['candidates']
                groups.append(g)
                window_eligible += g['eligible']
                total_refuted = [a + b for a, b in zip(total_refuted, g['refuted'])]
            eta = old[t['id'] + ':' + w['id']]
            for j, e in enumerate(inp['uniform_error_budgets_V']):
                refuted = total_refuted[j] > 0
                old_refuted = eta > F(e)
                screens.append({'trace': ti, 'window': wi, 'allowance_V': e, 'eligible_quartets': window_eligible,
                    'refuted_quartets': total_refuted[j], 'old_shape_minimum_error_V': str(eta), 'old_shape_refuted': old_refuted,
                    'status': 'ARBITRARY_POSITIVE_SPECTRUM_REFUTED' if refuted else 'NOT_EXCLUDED_BY_SELECTED_LOCAL_CLOSURES' if window_eligible else 'NO_CLOCK_EXACT_QUARTETS',
                    'additional_to_old_shape': refuted and not old_refuted})
        if time.monotonic() - began > protocol['phase_wall_seconds']:
            raise ValueError('registered phase wall cap')
    counts = {'source_traces': len(traces), 'source_samples': sum(len(t['times']) for t in traces),
        'trace_window_roles': len(traces) * len(inp['windows']), 'lag_roles': len(groups), 'lag_budget_roles': len(groups) * len(budgets),
        'candidates': sum(g['candidates'] for g in groups), 'clock_excluded': sum(g['clock_excluded'] for g in groups),
        'eligible_quartets': sum(g['eligible'] for g in groups), 'empty_lag_roles': sum(g['candidates'] == 0 for g in groups),
        'quartet_budget_decisions': sum(g['eligible'] for g in groups) * len(budgets),
        'refuted_quartets_by_budget': [sum(g['refuted'][j] for g in groups) for j in range(len(budgets))],
        'window_budget_statuses': dict(Counter(s['status'] for s in screens)),
        'additional_window_budget_exclusions': sum(s['additional_to_old_shape'] for s in screens)}
    for key in ['source_traces', 'source_samples', 'trace_window_roles', 'lag_roles', 'lag_budget_roles']:
        assert counts[key] == inp[key], key
    raw = bytes(table)
    assert len(raw) < 16777216
    report = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin,
        'source_binding_sha256': record.sha(record.HERE / 'source-binding.json'), 'source_traces': metadata,
        'counts': counts, 'groups': groups, 'window_budget_screens': screens,
        'table': {'path': 'results/quartets.csv.gz', 'canonical_bytes': len(raw), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
                  'rows': counts['candidates'], 'columns': 5, 'mask_definition': 'bit j=local closure refuted at budget j; -1=clock rejected'},
        'new_measurements': 0, 'new_source_bodies': 0, 'budgets_are_authored': True,
        'finite_positive_tau_realization_established': False, 'global_trace_realization_established': False,
        'equilibrium_voltage_identified': False, 'physical_validation': False, 'operating_authority': 'none'}
    return report, raw


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256')
    a = p.parse_args()
    path = record.HERE / 'results/study.json'
    table_path = record.HERE / 'results/quartets.csv.gz'
    if a.mode == 'capture' and (path.exists() or table_path.exists()):
        raise ValueError('preserve first result bodies')
    if a.mode == 'replay' and record.sha(path) != a.study_sha256:
        raise ValueError('external study identity')
    obj, raw = run(a.freeze_sha256)
    if a.mode == 'capture':
        table_path.parent.mkdir(parents=True, exist_ok=True)
        with table_path.open('xb') as f:
            f.write(gzip.compress(raw, mtime=0))
    else:
        with gzip.open(table_path, 'rb') as f:
            if f.read(16777217) != raw:
                raise ValueError('complete candidate table replay')
    obj['table'].update(gzip_sha256=record.sha(table_path), gzip_bytes=table_path.stat().st_size)
    if a.mode == 'capture':
        record.write(path, obj)
    elif path.read_bytes() != record.encoded(obj):
        raise ValueError('exact study replay')
    print({'status': 'PASS', 'mode': a.mode, 'counts': obj['counts'], 'study_sha256': record.sha(path)})
