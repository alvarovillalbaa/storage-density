"""Complete one-mode profile discovery and exact endpoint-certificate replay."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
import time
import kernel
import record
import sources


def classification(lower, upper):
    if lower['status'].startswith('UNRESOLVED') or upper['status'].startswith('UNRESOLVED'):
        return 'PROFILE_PARTIALLY_ENCLOSED'
    slow, fast = lower['status'] == 'LIMIT_COMPATIBLE', upper['status'] == 'LIMIT_COMPATIBLE'
    return 'ALL_POSITIVE_RATES' if slow and fast else 'UNBOUNDED_SLOW_RAY' if slow else 'UNBOUNDED_FAST_RAY' if fast else 'BOUNDED_PROFILE_ENCLOSED'


def execute(p, captured=None):
    began = time.monotonic()
    parent = sources.parent()
    cohort = sources.traces()
    traces = {t['id']: t for t in cohort}
    previous = {r['profile_id']: r for r in captured['profiles']} if captured else None
    profiles, ledger = [], []
    budget = F(p['budget_V'])
    for case in parent['cases']:
        eligible = case['status'] == 'FINITE_POSITIVE_SPECTRUM_WITNESS' and bool(case['rounds'])
        ledger.append({'trace_id': case['trace_id'], 'parent_status': case['status'], 'profiled_new_normalized_witness': eligible,
            'mode_count': len(case['rounds'][-1]['certificate']['primal']['finite_modes']) if eligible else 0})
        if not eligible:
            continue
        trace = traces[case['trace_id']]
        assert trace['canonical_time_voltage_sha256'] == case['canonical_time_voltage_sha256']
        y = [case['orientation'] * v for v in trace['voltages']]
        T = trace['times'][-1] - trace['times'][0]
        alpha = [(t - trace['times'][0]) / T for t in trace['times']]
        primal = case['rounds'][-1]['certificate']['primal']
        for j, mode in enumerate(primal['finite_modes']):
            name = case['trace_id'] + ':mode:' + str(j)
            mass, current = F(mode['mass_V']), F(mode['finite_x'])
            bases = kernel.base_intervals(alpha, primal, mode)
            baseline = kernel.endpoint(alpha, y, bases, mass, current, budget)
            assert baseline['feasible'], 'known finite witness remains feasible after conservative isolation'
            sides = []
            for direction, key in [('LOWER_RATE', 'lower'), ('UPPER_RATE', 'upper')]:
                proposal = previous[name][key]['proposal'] if previous else None
                sides.append(kernel.side(alpha, y, bases, primal, j, direction, p, proposal=proposal, allow_discovery=previous is None))
            lower, upper = sides
            assert F(lower['inner_x']) <= current and (upper['inner_x'] is None or current <= F(upper['inner_x']))
            profiles.append({'profile_id': name, 'trace_id': case['trace_id'], 'mode_index': j,
                'canonical_time_voltage_sha256': trace['canonical_time_voltage_sha256'], 'source_points': len(y),
                'window_duration_h': T, 'mass_V': mass, 'current_x': current, 'mass_at_least_budget': mass >= budget,
                'accepted_parent_prediction_sha256': primal['prediction_enclosure_sha256'],
                'baseline': baseline, 'lower': lower, 'upper': upper, 'status': classification(lower, upper),
                'fast_unbounded': upper['status'] == 'LIMIT_COMPATIBLE', 'slow_unbounded': lower['status'] == 'LIMIT_COMPATIBLE',
                'simultaneous_parameter_box': False, 'original_amplitude_or_asymptote_fixed': False})
            print(json.dumps({'profile': name, 'status': profiles[-1]['status'], 'completed': len(profiles)}), flush=True)
            if time.monotonic() - began > p['phase_wall_seconds']:
                raise ValueError('primary phase wall budget')
    sides = [r[k] for r in profiles for k in ['lower', 'upper']]
    cards = [r['baseline'] for r in profiles] + [s['closure'] for s in sides] + [a['inner'] for s in sides for a in s['attempts']]
    counts = {'source_traces': len(cohort), 'source_voltage_samples': sum(len(t['times']) for t in cohort), 'parent_roles_retained': len(ledger),
        'profiled_new_witnesses': sum(r['profiled_new_normalized_witness'] for r in ledger), 'profiles': len(profiles),
        'mode_source_point_roles': sum(r['source_points'] for r in profiles), 'full_endpoint_cards': len(cards),
        'full_endpoint_source_checks': sum(c['source_points_checked'] for c in cards), 'finite_boundary_attempts': sum(len(s['attempts']) for s in sides),
        'finite_boundary_brackets': sum(s['status'] == 'BOUNDARY_ENCLOSED' for s in sides),
        'compatible_limit_sides': sum(s['status'] == 'LIMIT_COMPATIBLE' for s in sides),
        'unresolved_sides': sum(s['status'].startswith('UNRESOLVED') for s in sides),
        'fast_unbounded_profiles': sum(r['fast_unbounded'] for r in profiles), 'slow_unbounded_profiles': sum(r['slow_unbounded'] for r in profiles),
        'fast_unbounded_mass_at_least_budget': sum(r['fast_unbounded'] and r['mass_at_least_budget'] for r in profiles),
        'slow_unbounded_mass_at_least_budget': sum(r['slow_unbounded'] and r['mass_at_least_budget'] for r in profiles),
        'statuses': dict(Counter(r['status'] for r in profiles))}
    assert (counts['source_traces'], counts['source_voltage_samples'], len(ledger), counts['profiled_new_witnesses'], len(profiles), counts['mode_source_point_roles']) == (18, 25938, 18, 9, 68, 97988)
    return {'status': 'PASS', 'version': record.VERSION, 'parent_report_sha256': '25566a8d73aa3ad60a963fc71dbc600abb99b8b023c067d4fe7d3ed701c25f7d',
        'parent_ledger': ledger, 'profiles': profiles, 'counts': counts, 'limits': p['limits'], 'floating_discovery_replayed': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    path = record.HERE / 'results/study.json'
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
        d = execute(p)
        record.write(path, d)
    else:
        assert record.sha(path) == a.study_sha256
        d = execute(p, record.load(path))
        assert path.read_bytes() == record.encoded(d), 'exact profile-certificate replay'
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(path), 'counts': d['counts']}))
