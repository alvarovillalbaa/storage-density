"""Complete conditional profile tables with exact rates and model time constants."""
import argparse
import csv
from fractions import Fraction as F
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/mode-rate-profile-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import record

FREEZE = 'f1d28da4e58b38dac2e396b02ffc80efae03a6a28e9eba49b26efd7652c17036'
STUDY = '611fd6a5dd7163d158473556dedfd91bffcb25e31e5167526973a7c4cef41a63'
AUDIT = '326a38026b73aa62da3fa1741c01f67c68f3ec872859caf89326c6012fc58e6e'


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    tables = {'roles': d['parent_ledger'], 'profiles': [], 'sides': [], 'endpoints': [], 'outer-points': []}
    for r in d['profiles']:
        lo, hi = r['lower']['inner_x'], r['upper']['inner_x']
        T = F(r['window_duration_h'])
        tables['profiles'].append({k: r[k] for k in ['profile_id', 'trace_id', 'mode_index', 'source_points',
            'mass_V', 'current_x', 'status', 'fast_unbounded', 'slow_unbounded', 'mass_at_least_budget']} | {
            'window_duration_h': str(T), 'current_mathematical_tau_h': str(T / F(r['current_x'])),
            'inner_minimum_x': lo, 'inner_maximum_x': hi, 'maximum_x_is_infinity': hi is None,
            'inner_minimum_mathematical_tau_h': '0' if hi is None else str(T / F(hi)),
            'inner_maximum_mathematical_tau_h': None if F(lo) == 0 else str(T / F(lo)),
            'maximum_tau_is_infinity': F(lo) == 0, 'physical_parameter_identified': False,
            'simultaneous_parameter_box': False, 'original_amplitude_or_asymptote_fixed': False})
        tables['endpoints'].append({'profile_id': r['profile_id'], 'endpoint_id': 'baseline', **r['baseline']})
        for key in ['lower', 'upper']:
            s = r[key]
            tables['sides'].append({'profile_id': r['profile_id'], 'direction': s['direction'], 'status': s['status'],
                'inner_x': s['inner_x'], 'outer_x': s['outer_x'], 'relative_boundary_gap': s['relative_boundary_gap'],
                'attempts': len(s['attempts']), 'closure_error_upper_V': s['closure']['error_upper_V'],
                'closure_above_margin_lower_V': s['closure']['above_corridor_margin_lower_V'],
                'closure_below_margin_lower_V': s['closure']['below_corridor_margin_lower_V']})
            tables['endpoints'].append({'profile_id': r['profile_id'], 'endpoint_id': key + ':closure', **s['closure']})
            for j, a in enumerate(s['attempts']):
                tables['endpoints'].append({'profile_id': r['profile_id'], 'endpoint_id': key + ':inner:' + str(j), **a['inner']})
                tables['outer-points'].append({'profile_id': r['profile_id'], 'attempt': j, 'backoff': a['backoff'], **a['outer']})
    raw = {}
    for label, rows in tables.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['mode-rate-profile-' + label + '.csv'] = stream.getvalue().encode()
    finite_gaps = [F(s['relative_boundary_gap']) for r in d['profiles'] for s in [r['lower'], r['upper']] if s['relative_boundary_gap'] is not None and s['status'] == 'BOUNDARY_ENCLOSED']
    summary = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': d['counts'], 'maximum_relative_finite_boundary_gap': str(max(finite_gaps)) if finite_gaps else None,
        'fast_unbounded_profiles_with_mass_at_least_budget': [r['profile_id'] for r in d['profiles'] if r['fast_unbounded'] and r['mass_at_least_budget']],
        'slow_unbounded_profiles_with_mass_at_least_budget': [r['profile_id'] for r in d['profiles'] if r['slow_unbounded'] and r['mass_at_least_budget']],
        'CSV_sha256': {n: record.hashlib.sha256(v).hexdigest() for n, v in raw.items()},
        'CSV_rows': {'mode-rate-profile-' + n + '.csv': len(v) for n, v in tables.items()},
        'CSV_cells': sum(len(v) * len(v[0]) for v in tables.values()),
        'physical_parameter_identified': False, 'simultaneous_parameter_box': False, 'floating_discovery_replayed': False}
    return summary, tables, raw


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    summary, _, raw = analyze()
    path = OUT / 'mode-rate-profile-analysis.json'
    if a.check:
        assert path.read_bytes() == record.encoded(summary)
        for name, body in raw.items():
            assert (OUT / name).read_bytes() == body
    else:
        for name, body in raw.items():
            with (OUT / name).open('xb') as f:
                f.write(body)
        record.write(path, summary)
    print(summary)
