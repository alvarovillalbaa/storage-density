"""All four infinite-line walls,three widths and full source-view provenance."""
import argparse
from fractions import Fraction as Q
import json
import kernel
import record


def run(pin, p):
    old = record.source_metadata()
    pi = tuple(map(Q, old['pi_interval']))
    profiles, widths, points = [], [], []
    cell_count = 0
    qs = list(map(Q, p['quantiles']))
    for source in old['profiles']:
        w = Q(source['w'])
        a, d, J = [tuple(map(Q, source[k])) for k in ['a', 'd', 'J']]
        nodes = [tuple(map(Q, row)) for row in record.body(source)['nodes']]
        kappa = kernel.curvature(a, w)
        root = kernel.sqrt_pair(kappa)
        tail = kernel.inverse(root)
        profiles.append({'profile_id': source['w'], 'w': source['w'], 'a': source['a'], 'd': source['d'],
            'source_integrand_binding': source['integrand_binding'], 'source_J': source['J'],
            'energy_over_epsilon': source['J'], 'energy_over_sqrt_b': source['surface_coefficient_over_sqrt_b'],
            'well_curvature': kappa, 'inverse_tail_length_times_epsilon': kernel.out(root),
            'tail_length_over_epsilon': kernel.out(tail),
            'tail_length_over_sqrt_b': kernel.out(kernel.product(tail, kernel.inverse(pi))),
            'maximum_gradient_times_epsilon': nodes[-1],
            'full_pure_phase_width': 'INFINITE', 'unique_up_to_translation_and_reflection': True,
            'finite_neumann_profile_identified': False})
        boxes = {}
        for q in qs:
            integral, cells = kernel.width(nodes, d, p['quadrature_cells_per_half'], q)
            cell_count += cells
            assert integral[0] > 0 and (integral[1]-integral[0])/integral[0] <= Q(p['maximum_width_relative_enclosure'])
            role_id = source['w']+':q'+str(q)
            widths.append({'role_id': role_id, 'profile_id': source['w'], 'q': q, 'upper_fraction': 1-q,
                'width_over_epsilon': integral, 'width_over_sqrt_b': kernel.out(kernel.product(integral, kernel.inverse(pi))),
                'energy_width_product_over_epsilon_squared': kernel.out(kernel.product(J, integral)),
                'width_over_tail_length': kernel.out(kernel.product(integral, root)),
                'reciprocal_quadrature_cells': cells, 'relative_enclosure_target_met': True})
            boxes[q] = (-integral[1]/2, -integral[0]/2)
            boxes[1-q] = (integral[0]/2, integral[1]/2)
        boxes[Q(1, 2)] = (Q(0), Q(0))
        for q, x in sorted(boxes.items()):
            points.append({'profile_id': source['w'], 'fraction_across_binodal_gap': q,
                'composition': kernel.concentration(a, q), 'position_over_epsilon': kernel.out(x),
                'origin': 'exact_center_composition_one_half'})
    by_w = {row['w']: row for row in profiles}
    views = []
    for source in old['views']:
        mixed = source['coexistence_interior']
        exists = source['w'] in by_w
        assert not mixed or exists
        views.append({k: source[k] for k in ['view_id', 'w', 'mean', 'source_state_ids']}|
            {'parent_coexistence_interior': mixed, 'parent_positive_b_uniform_unique_global': source['positive_b_uniform_unique_global'],
             'potential_wall_profile_id': source['w'] if exists else None,
             'width_role_ids': [source['w']+':q'+str(q) for q in qs] if mixed else [],
             'finite_domain_optimizer_transferred': False})
    counts = {'potentials': len(profiles), 'quantile_width_roles': len(widths), 'implicit_profile_points': len(points),
        'source_integrand_nodes_reopened': 4*2049, 'reciprocal_quadrature_cells': cell_count,
        'source_views': len(views), 'old_state_labels_preserved': sum(len(v['source_state_ids']) for v in views),
        'coexistence_view_width_references': sum(len(v['width_role_ids']) for v in views),
        'source_interior_views': sum(v['parent_coexistence_interior'] for v in views),
        'source_uniform_global_views': sum(v['parent_positive_b_uniform_unique_global'] for v in views)}
    assert (len(profiles), len(widths), len(points), len(views), cell_count) == (4, 12, 28, 147, 8704)
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'counts': counts, 'profiles': profiles, 'widths': widths, 'points': points, 'source_views': views,
        'pi_interval': old['pi_interval'], 'unit_roles': p['unit_roles'], 'limits': p['limits'],
        'infinite_line_relative_energy_minimum_proved': True, 'implicit_stationary_wall_characterized': True,
        'finite_domain_optimizer_identified': False, 'old_state_labels_reclassified': False,
        'physical_interface_width_identified': False, 'new_measurements': 0, 'physical_validation': False,
        'native_admission': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
