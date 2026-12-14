"""Frozen four integrals and complete 147-view/180-role small-gradient study."""
import argparse
from collections import Counter
import json
import time
import kernel
import record


def execute(p, mode):
    began = time.monotonic()
    data = record.cohort()
    profiles = []
    for i, source in enumerate(data['profiles']):
        body, summary = kernel.integral_profile(source, p)
        summary['integrand_binding'] = record.container(i, body, mode)
        profiles.append(summary)
    by_w = {r['w']: r for r in profiles}
    views, roles = [], []
    for view in data['views']:
        mixed = view['H1_attainment'] == 'INFIMUM_NOT_ATTAINED'
        row = {'view_id': view['view_id'], 'w': view['w'], 'mean': view['mean'], 'source_state_ids': view['source_state_ids'],
            'coexistence_interior': mixed, 'positive_b_uniform_unique_global': not mixed,
            'sharp_limit_over_sqrt_b': by_w[view['w']]['surface_coefficient_over_sqrt_b'] if mixed else ['0', '0'],
            'finite_role_ids': []}
        if mixed:
            for N in p['resolution_levels']:
                role = kernel.finite(view, by_w[view['w']], N)
                roles.append(role)
                row['finite_role_ids'].append(role['role_id'])
        views.append(row)
    counts = {'parameter_views': len(views), 'old_state_labels_preserved': sum(len(v['source_state_ids']) for v in views),
        'interior_coexistence_views': sum(v['coexistence_interior'] for v in views), 'uniform_global_views': sum(v['positive_b_uniform_unique_global'] for v in views),
        'interface_integrals': len(profiles), 'integrand_nodes': len(profiles)*(2*p['quadrature_cells_per_half']+1),
        'concave_quadrature_cells': len(profiles)*p['quadrature_cells_per_half'], 'finite_stiffness_roles': len(roles),
        'strictly_tighter_old_upper_bounds': sum(v['old_recovery_upper_strictly_improved'] for v in roles),
        'positive_all_field_lowers': sum(v['all_field_energy_excess_lower'] > 0 for v in roles),
        'lower_branches': dict(Counter(v['lower_bound_branch'] for v in roles)),
        'canonical_integrand_bytes': sum(r['integrand_binding']['canonical_bytes'] for r in profiles),
        'gzip_integrand_bytes': sum(r['integrand_binding']['gzip_bytes'] for r in profiles)}
    assert (counts['parameter_views'], counts['old_state_labels_preserved'], counts['interior_coexistence_views'], counts['uniform_global_views'], len(roles)) == (147, 1470, 60, 87, 180)
    assert counts['canonical_integrand_bytes'] <= p['maximum_total_canonical_integrand_bytes']
    assert time.monotonic()-began < p['phase_wall_seconds']
    return {'status': 'PASS', 'version': record.VERSION, 'cohort': data, 'profiles': profiles, 'views': views, 'finite_roles': roles,
        'pi_interval': kernel.pi(), 'counts': counts, 'limits': p['limits'], 'parent_pins': record.PINS,
        'sharp_limit_theorem': 'For each fixed interior coexistence mean,lim_b_down_0 (min E_b-f(a))/sqrt(b)=J(w)/pi. One free-boundary interface on[0,1].'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    target = record.HERE / 'results/study.json'
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-study-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
    else:
        assert record.sha(target) == a.study_sha256
    d = execute(p, a.mode)
    if a.mode == 'capture':
        record.write(target, d)
    else:
        assert target.read_bytes() == record.encoded(d)
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(target), 'counts': d['counts']}))
