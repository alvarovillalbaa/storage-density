"""Complete finite-point/continuum tables and outward threshold-role summaries."""
import argparse
import csv
from fractions import Fraction as F
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/normalized-spectrum-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '5d6e745dfe6969ecf2e2f1c8d1987d13a8a091b61bacbfbe0206f11d9d2a1fd8'
STUDY = '25566a8d73aa3ad60a963fc71dbc600abb99b8b023c067d4fe7d3ed701c25f7d'
AUDIT = 'c4f55bac394669ac86be2125335d2848b5ffeb41101b9c1cbbd14fa653958b26'


def outward_mV(q):
    x = F(q) * 10**9
    return [f'{v // 10**6}.{v % 10**6:06d}' for v in [x.__floor__(), x.__ceil__()]]


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    tables = {n: [] for n in ['roles', 'rounds', 'modes', 'covers', 'predictions', 'boundaries']}
    new_cards = []
    for r in d['cases']:
        trace = r['trace_id']
        lo, hi = r['uniform_error_bounds_V']
        lower, upper = outward_mV(lo)[0], outward_mV(hi)[1]
        tables['roles'].append({'trace_id': trace, 'status': r['status'], 'targeted_parent_open': r['targeted_parent_open'],
            'newly_resolved_parent_open': r['newly_resolved_parent_open'], 'source_points': r['source_points'],
            'certificate_rounds': len(r['rounds']), 'parent_lower_V': r['parent_bounds_V'][0], 'parent_upper_V': r['parent_bounds_V'][1],
            'new_lower_V': lo, 'new_upper_V': hi, 'lower_mV_outward': lower, 'upper_mV_outward': upper})
        if r['targeted_parent_open']:
            new_cards.append({'trace_id': trace, 'status': r['status'], 'bounds_mV_outward': [lower, upper]})
        b = r['strict_boundary']
        pair = b['pair_indices']
        tables['boundaries'].append({'trace_id': trace, 'maximum_monotonic_violation_V': b['maximum_monotonic_violation_V'],
            'pair_first_source_index': pair[0] if pair else None, 'pair_last_source_index': pair[1] if pair else None,
            'full_source_range_V': b['full_source_range_V'], 'nonattainment_exclusion': b['nonattainment_exclusion'],
            'constant_can_fit_range_at_budget': F(b['full_source_range_V']) <= F(1, 500)})
        for item in r['rounds']:
            j, proposal, c = item['round'], item['proposal'], item['certificate']
            cover, primal = c['cover'], c['primal']
            tables['rounds'].append({'trace_id': trace, 'round': j, 'discovery_rates': len(proposal['rates_x']),
                'floating_row_solves': len(proposal['floating_steps']), 'weight_seed_failure': proposal['weight_seed_failure'],
                'finite_modes': len(primal['finite_modes']), 'full_point_error_upper_V': primal['full_point_error_upper_V'],
                'all_rate_error_lower_V': c['all_rate_error_lower_V'], 'cover_cells': cover['leaves'], 'cover_status': cover['status'],
                'repair_B_upper': cover['B_upper'], 'repair_B_gap': cover['B_gap']})
            for k, mode in enumerate(primal['finite_modes']):
                tables['modes'].append({'trace_id': trace, 'round': j, 'mode_index': k, **mode,
                    'mathematical_tau_h': str(F(24) / F(mode['finite_x'])), 'physical_parameter_identified': False})
            for k, (left, right) in enumerate(zip(cover['breakpoints_x'], cover['breakpoints_x'][1:])):
                tables['covers'].append({'trace_id': trace, 'round': j, 'cell_index': k, 'left_x': left,
                    'right_x': right, 'right_is_infinity': right is None, 'global_repair_B_upper': cover['B_upper']})
            for k, (left, right) in enumerate(primal['prediction_enclosures']):
                tables['predictions'].append({'trace_id': trace, 'round': j, 'source_index': k,
                    'lower_oriented_V': str(F(left, 1 << 40)), 'upper_oriented_V': str(F(right, 1 << 40))})
    raw = {}
    for label, rows in tables.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['normalized-spectrum-' + label + '.csv'] = stream.getvalue().encode()
    summary = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': d['counts'], 'new_role_cards': new_cards,
        'finite_primal_replacements_of_closure_modes': sum(m['discovery_x'] in [None, '0'] for r in d['cases'] for q in r['rounds'] for m in q['certificate']['primal']['finite_modes']),
        'open_cover_repair_gaps': sum(q['certificate']['cover']['status'] == 'COVER_GAP_OPEN_VALID_UPPER' for r in d['cases'] for q in r['rounds']),
        'CSV_sha256': {n: record.hashlib.sha256(v).hexdigest() for n, v in raw.items()},
        'CSV_rows': {'normalized-spectrum-' + n + '.csv': len(v) for n, v in tables.items()},
        'CSV_cells': sum(len(v) * len(v[0]) for v in tables.values()),
        'physical_RC_equilibrium_or_metrology_identified': False, 'floating_discovery_replayed': False}
    return summary, tables, raw


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    summary, _, raw = analyze()
    path = OUT / 'normalized-spectrum-analysis.json'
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
