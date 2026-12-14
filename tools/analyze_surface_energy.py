"""Complete interface/field-bound tables and outward dimensionless displays."""
import argparse
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/surface-energy-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record

FREEZE = '8d5844a9704c8ad6e1324a58d21b32044f5f3d58ea2dcedba704da1ace0a4d04'
STUDY = '431c54bcb3c9e6179a3b3518757b4354fd65bc320abfff59342743c2c4540254'
AUDIT = '5e99dd19711a4f6d2297d5c57898e181b73c3c2a833590edb0f43d4ab51b40f9'
UNITS = {'composition_fraction': '1', 'interaction_w': '1', 'normalized_coordinate': '1',
    'dimensionless_energy_excess': '1', 'gradient_b': '1', 'epsilon_sqrt_b_over_pi': '1', 'surface_coefficient_over_sqrt_b': '1'}


def outward(q):
    s = 10**9
    x = Q(q)*s
    def fixed(n):
        return ('-' if n < 0 else '')+f'{abs(n)//s}.{abs(n)%s:09d}'
    return [fixed(x.__floor__()), fixed(x.__ceil__())]


def analyze():
    p = record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    tables = {'profiles': [], 'views': [], 'finite': [], 'nodes': []}
    catalogue = {'version': 'en02/surface-energy/integrand-catalogue/1.0.0', 'study_sha256': STUDY, 'units': UNITS,
        'integrands': [], 'accepted_parent_reports': record.PINS}
    for r in d['profiles']:
        body = record.read(r['integrand_binding'])
        catalogue['integrands'].append({'w': r['w'], **r['integrand_binding']})
        lo, hi = r['surface_coefficient_over_sqrt_b']
        tables['profiles'].append({'w': r['w'], 'binodal_lower': r['a'][0], 'binodal_upper': r['a'][1],
            'J_lower': r['J'][0], 'J_upper': r['J'][1], 'surface_lower': lo, 'surface_upper': hi,
            'display_lower': outward(lo)[0], 'display_upper': outward(hi)[1], 'physical_surface_energy': False})
        for i, g in enumerate(body['nodes']):
            tables['nodes'].append({'w': r['w'], 'node': i, 't': str(Q(i, 2*p['quadrature_cells_per_half'])), 'g_lower': g[0], 'g_upper': g[1]})
    for r in d['views']:
        tables['views'].append({k: r[k] for k in ['view_id', 'w', 'mean', 'coexistence_interior', 'positive_b_uniform_unique_global']} |
            {'limit_lower': r['sharp_limit_over_sqrt_b'][0], 'limit_upper': r['sharp_limit_over_sqrt_b'][1], 'old_state_labels': len(r['source_state_ids'])})
    for r in d['finite_roles']:
        tables['finite'].append({k: r[k] for k in ['role_id', 'view_id', 'N', 'epsilon', 'transition_width_upper',
            'minimum_plateau_length_lower', 'inventory_residual', 'avoid_one_well_energy_lower', 'cross_both_wells_energy_lower',
            'all_field_energy_excess_lower', 'regularized_trial_energy_excess_upper', 'lower_bound_branch',
            'old_recovery_coefficient_upper', 'old_recovery_upper_strictly_improved']} |
            {'b_lower': r['b_interval'][0], 'b_upper': r['b_interval'][1], 'scaled_lower': r['infimum_excess_over_sqrt_b'][0],
                'scaled_upper': r['infimum_excess_over_sqrt_b'][1], 'physical_validation': False})
    raw = {}
    for name, rows in tables.items():
        f = io.StringIO(newline='')
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        raw['surface-energy-'+name+'.csv'] = f.getvalue().encode()
    comparisons = {}
    for N in p['resolution_levels']:
        rows = [r for r in d['finite_roles'] if r['N'] == N]
        improvements = [1-Q(r['infimum_excess_over_sqrt_b'][1])/Q(r['old_recovery_coefficient_upper']) for r in rows]
        comparisons[str(N)] = {'bound_ceiling_fractional_reduction_range': [outward(min(improvements))[0], outward(max(improvements))[1]],
            'positive_lower_count': sum(Q(r['all_field_energy_excess_lower']) > 0 for r in rows)}
    summary = {'status': 'PASS', 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'counts': d['counts'], 'surface_coefficient_displays': {r['w']: [r['display_lower'], r['display_upper']] for r in tables['profiles']},
        'finite_ceiling_comparisons': comparisons, 'physical_validation': False, 'bound_improvement_is_not_optimizer_improvement': True,
        'CSV_sha256': {n: record.hashlib.sha256(v).hexdigest() for n, v in raw.items()},
        'CSV_rows': {'surface-energy-'+n+'.csv': len(v) for n, v in tables.items()},
        'CSV_cells': sum(len(v)*len(v[0]) for v in tables.values()),
        'catalogue_sha256': record.hashlib.sha256(record.encoded(catalogue)).hexdigest()}
    return summary, tables, raw, catalogue


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    summary, _, raw, catalogue = analyze()
    for name, obj in [('surface-energy-analysis.json', summary), ('surface-energy-integrand-catalogue.json', catalogue)]:
        if a.check:
            assert (OUT / name).read_bytes() == record.encoded(obj)
        else:
            record.write(OUT / name, obj)
    for name, data in raw.items():
        if a.check:
            assert (OUT / name).read_bytes() == data
        else:
            with (OUT / name).open('xb') as f:
                f.write(data)
    print({'status': 'PASS', 'counts': summary['counts'], 'CSV_rows': summary['CSV_rows'], 'CSV_cells': summary['CSV_cells']})
