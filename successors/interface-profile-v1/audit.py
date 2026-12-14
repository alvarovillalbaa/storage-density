"""Independent192bit source nodes and160bit reciprocal wall quadrature."""
import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
import record


def need(value, message):
    if not value:
        raise ValueError(message)


def round_pair(a, bits=160):
    scale = 2**bits
    return Q((a[0]*scale).__floor__(), scale), Q((a[1]*scale).__ceil__(), scale)


def multiply(a, b):
    values = [x*y for x in a for y in b]
    return min(values), max(values)


def reciprocal(a):
    need(0 < a[0] <= a[1], 'strict positive inverse')
    return round_pair((Q(1)/a[1], Q(1)/a[0]))


def compare(outer, inner, where='study'):
    interval = False
    if isinstance(inner, (list, tuple)) and len(inner) == 2:
        try:
            interval = all(isinstance(v, (str, Q)) and Q(v).denominator > 0 for v in inner)
        except ValueError:
            pass
    if interval:
        need(isinstance(outer, (list, tuple)) and len(outer) == 2, 'interval shape:'+where)
        a, b = map(Q, outer)
        c, d = map(Q, inner)
        need(a <= c <= d <= b, 'independent containment:'+where)
        return 1
    if isinstance(inner, dict):
        need(isinstance(outer, dict) and set(outer) == set(inner), 'complete record keys:'+where)
        return sum(compare(outer[k], v, where+'/'+k) for k, v in inner.items())
    if isinstance(inner, (list, tuple)):
        need(isinstance(outer, (list, tuple)) and len(outer) == len(inner), 'complete record length:'+where)
        return sum(compare(a, b, where+'/'+str(i)) for i, (a, b) in enumerate(zip(outer, inner)))
    value = record.pack(inner)
    need(outer == value and type(outer) is type(value), 'record scalar:'+where)
    return 0


def quadrature(nodes, d, N, q):
    need(0 < q < Q(1, 2) and (2*q*N).denominator == 1 and len(nodes) == 2*N+1, 'interior aligned reciprocal quadrature')
    start = int(2*q*N)
    low = high = Q(0)
    for k in range(start, N):
        a, m, b = [reciprocal(nodes[j]) for j in [2*k, 2*k+1, 2*k+2]]
        low += m[0]
        high += (a[1]+b[1])/2
    return d[0]*low/N, d[1]*high/N


def reconstruct(pin, report):
    p = record.checked(pin)
    for mod in list(sys.modules.values()):
        filename = getattr(mod, '__file__', None)
        need(not filename or Path(filename).resolve() not in [record.HERE/'kernel.py', record.HERE/'study.py'], 'primary imported')
    old = record.source_metadata()
    num = record.arithmetic()
    N = p['quadrature_cells_per_half']
    need(N == 1024 and p['quantiles'] == ['1/16', '1/8', '1/4'], 'fixed full quantile cohort')
    pi = num.pi()
    profiles, widths, points = [], [], []
    qs = list(map(Q, p['quantiles']))
    source_profiles = {s['w']: s for s in old['cohort']['profiles']}
    nodes_checked = cells = 0
    need(len(report['profiles']) == 4, 'complete potential cohort')
    for index, source in enumerate(old['profiles']):
        basis = source_profiles[source['w']]
        fa = num.certify_source(basis)
        body = record.body(source)
        nodes = []
        for i, carried in enumerate(body['nodes']):
            independent = num.node(basis, Q(i, 2*N), fa)
            num.inside(carried, independent)
            nodes.append(independent)
            nodes_checked += 1
        a = tuple(map(Q, source['a']))
        w = Q(source['w'])
        d = 1-2*a[1], 1-2*a[0]
        curvature = 1/(a[1]*(1-a[1]))-2*w, 1/(a[0]*(1-a[0]))-2*w
        need(curvature[0] > 0, 'strict binodal curvature')
        root = num.root(curvature[0])[0], num.root(curvature[1])[1]
        tail = reciprocal(root)
        inherited = report['profiles'][index]
        for key, source_key in [('w', 'w'), ('a', 'a'), ('d', 'd'), ('source_J', 'J'), ('energy_over_epsilon', 'J'),
            ('energy_over_sqrt_b', 'surface_coefficient_over_sqrt_b'), ('source_integrand_binding', 'integrand_binding')]:
            need(inherited[key] == source[source_key], 'exact inherited profile field:'+key)
        profiles.append({'profile_id': source['w'], 'w': source['w'], 'a': source['a'], 'd': source['d'],
            'source_integrand_binding': source['integrand_binding'], 'source_J': source['J'],
            'energy_over_epsilon': source['J'], 'energy_over_sqrt_b': source['surface_coefficient_over_sqrt_b'],
            'well_curvature': curvature, 'inverse_tail_length_times_epsilon': root, 'tail_length_over_epsilon': tail,
            'tail_length_over_sqrt_b': multiply(tail, reciprocal(pi)), 'maximum_gradient_times_epsilon': nodes[-1],
            'full_pure_phase_width': 'INFINITE', 'unique_up_to_translation_and_reflection': True,
            'finite_neumann_profile_identified': False})
        positions = {Q(1, 2): (Q(0), Q(0))}
        for q in qs:
            integral = quadrature(nodes, d, N, q)
            count = N-int(2*q*N)
            cells += count
            role = next(r for r in report['widths'] if r['role_id'] == source['w']+':q'+str(q))
            lo, hi = map(Q, role['width_over_epsilon'])
            need(0 < lo <= hi and (hi-lo)/lo <= Q(p['maximum_width_relative_enclosure']), 'registered full relative-width target')
            widths.append({'role_id': source['w']+':q'+str(q), 'profile_id': source['w'], 'q': q, 'upper_fraction': 1-q,
                'width_over_epsilon': integral, 'width_over_sqrt_b': multiply(integral, reciprocal(pi)),
                'energy_width_product_over_epsilon_squared': multiply(tuple(map(Q, source['J'])), integral),
                'width_over_tail_length': multiply(integral, root), 'reciprocal_quadrature_cells': count,
                'relative_enclosure_target_met': True})
            positions[q] = -integral[1]/2, -integral[0]/2
            positions[1-q] = integral[0]/2, integral[1]/2
        for q, x in sorted(positions.items()):
            values = [q+(1-2*q)*v for v in a]
            points.append({'profile_id': source['w'], 'fraction_across_binodal_gap': q,
                'composition': (min(values), max(values)), 'position_over_epsilon': x,
                'origin': 'exact_center_composition_one_half'})
    by_w = {r['w']: r for r in profiles}
    views = []
    for source in old['views']:
        mixed, exists = source['coexistence_interior'], source['w'] in by_w
        need(not mixed or exists, 'coexistence source join')
        views.append({k: source[k] for k in ['view_id', 'w', 'mean', 'source_state_ids']}|
            {'parent_coexistence_interior': mixed, 'parent_positive_b_uniform_unique_global': source['positive_b_uniform_unique_global'],
             'potential_wall_profile_id': source['w'] if exists else None,
             'width_role_ids': [source['w']+':q'+str(q) for q in qs] if mixed else [],
             'finite_domain_optimizer_transferred': False})
    counts = {'potentials': len(profiles), 'quantile_width_roles': len(widths), 'implicit_profile_points': len(points),
        'source_integrand_nodes_reopened': nodes_checked, 'reciprocal_quadrature_cells': cells,
        'source_views': len(views), 'old_state_labels_preserved': sum(len(v['source_state_ids']) for v in views),
        'coexistence_view_width_references': sum(len(v['width_role_ids']) for v in views),
        'source_interior_views': sum(v['parent_coexistence_interior'] for v in views),
        'source_uniform_global_views': sum(v['parent_positive_b_uniform_unique_global'] for v in views)}
    need((len(profiles), len(widths), len(points), nodes_checked, cells) == (4, 12, 28, 8196, 8704), 'complete matrix')
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
        'counts': counts, 'profiles': profiles, 'widths': widths, 'points': points, 'source_views': views,
        'pi_interval': old['pi_interval'], 'unit_roles': p['unit_roles'], 'limits': p['limits'],
        'infinite_line_relative_energy_minimum_proved': True, 'implicit_stationary_wall_characterized': True,
        'finite_domain_optimizer_identified': False, 'old_state_labels_reclassified': False,
        'physical_interface_width_identified': False, 'new_measurements': 0, 'physical_validation': False,
        'native_admission': False, 'operating_authority': 'none'}
    return expected


def verify(report, pin, study_sha):
    expected = reconstruct(pin, report)
    checked = compare(report, expected)
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha,
        'counts': expected['counts'], 'independently_contained_intervals': checked, 'source_nodes_recomputed': 8196,
        'new_width_cells_rechecked': 8704, 'integer_log_bits': 192, 'integer_log_terms': 96,
        'reciprocal_rounding_bits': 160, 'primary_kernel_imported': False,
        'shared_source_nodes_written_wall_theory_and_quadrature_rule': True, 'formal_proof_checker': False,
        'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    need(record.sha(record.HERE/'results/study.json') == args.study_sha256, 'external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    result = verify(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
