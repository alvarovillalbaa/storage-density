"""Separate integer-log source reconstruction, shifted widths and endpoint signs."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
from pathlib import Path
import sys
import record


def compare(outer, inner, where='report'):
    interval = isinstance(inner, (tuple, list)) and len(inner) == 2 and all(isinstance(x, Q) for x in inner)
    if interval:
        assert isinstance(outer, (tuple, list)) and len(outer) == 2, where
        a, b = map(Q, outer)
        assert a <= inner[0] <= inner[1] <= b, where
        return 1
    if isinstance(inner, dict):
        assert isinstance(outer, dict) and set(outer) == set(inner), where
        return sum(compare(outer[k], v, where+'/'+k) for k, v in inner.items())
    if isinstance(inner, (tuple, list)):
        assert isinstance(outer, (tuple, list)) and len(outer) == len(inner), where
        return sum(compare(a, b, where+'/'+str(i)) for i, (a, b) in enumerate(zip(outer, inner, strict=True)))
    expected = record.pack(inner)
    assert outer == expected and type(outer) is type(expected), where
    return 0


def reciprocal(pair):
    a, b = pair
    assert 0 < a <= b
    n = 2**160
    return Q(((1/b)*n).__floor__(), n), Q(((1/a)*n).__ceil__(), n)


def integrate(nodes, gap, N, q, eta, num):
    assert 0 < q < Q(1, 2) and (2*q*N).denominator == 1 and len(nodes) == 2*N+1
    assert 0 <= eta[0] <= eta[1]
    def value(j):
        lo, hi = nodes[j]
        if eta == (Q(0), Q(0)):
            return reciprocal((lo, hi))
        a, b = lo*lo-2*eta[1], hi*hi-2*eta[0]
        assert 0 < a <= b
        return reciprocal((num.root(a)[0], num.root(b)[1]))
    inverse = {j: value(j) for j in range(int(4*q*N), 2*N+1)}
    lower = upper = Q(0)
    for k in range(int(2*q*N), N):
        lower += inverse[2*k+1][0]
        upper += (inverse[2*k][1]+inverse[2*k+2][1])/2
    return gap[0]*lower/N, gap[1]*upper/N


def endpoint_check(ep, basis, minimum, eta, q, tolerance, num):
    assert ep['status'] == 'FINITE_NEUMANN_ENDPOINT_ENCLOSED'
    left, right = map(Q, ep['lower_composition'])
    a, b = map(Q, basis['a'])
    assert b < left < right < q+(1-2*q)*a < Q(1, 2) and right-left <= tolerance
    assert isinstance(ep['bisection_iterations'], int) and 0 < ep['bisection_iterations'] <= 80
    def residual(x):
        f = num.free(x, Q(basis['w']))
        return f[0]-minimum[1]-eta[1], f[1]-minimum[0]-eta[0]
    l, r = residual(left), residual(right)
    assert l[1] < 0 < r[0]
    expected = {'status': 'FINITE_NEUMANN_ENDPOINT_ENCLOSED', 'lower_composition': ep['lower_composition'],
        'amplitude_interval': (Q(1, 2)-right, Q(1, 2)-left), 'left_residual': l, 'right_residual': r,
        'bisection_iterations': ep['bisection_iterations'],
        'stiffness_definition': 'b=2/J(delta)^2 from unchanged exact period integral',
        'numeric_period_or_stiffness_computed': False, 'global_minimum_claimed': False}
    compare(ep, expected, 'endpoint')
    assert Q(ep['left_residual'][1]) < 0 < Q(ep['right_residual'][0])
    return ep


def old_join(card, basis, minimum, q, p, num):
    base = {'card_id': card['id'], 'w': card['w'], 'delta': card['delta'], 'q': q,
            'source_status': card['status'], 'old_replication_slots': 3,
            'old_card_sha256': record.digest(card), 'old_classification_rewritten': False}
    if card['status'] == 'NO_SYMMETRIC_MONOTONE_ORBIT':
        return {**base, 'status': 'NO_SOURCE_FINITE_ORBIT', 'depth_to_quantile_ratio': None}
    a, b = map(Q, basis['a'])
    lq, hq = q+(1-2*q)*a, q+(1-2*q)*b
    turn = Q(1, 2)-Q(card['delta'])
    if turn > hq:
        return {**base, 'status': 'SOURCE_ORBIT_DOES_NOT_CROSS_BULK_QUANTILES', 'depth_to_quantile_ratio': None}
    if turn >= lq:
        return {**base, 'status': 'UNRESOLVED_QUANTILE_MEMBERSHIP', 'depth_to_quantile_ratio': None}
    f = num.free(turn, Q(card['w']))
    ql, qh = num.free(lq, Q(card['w'])), num.free(hq, Q(card['w']))
    eta = f[0]-minimum[1], f[1]-minimum[0]
    Wq = ql[0]-minimum[1], qh[1]-minimum[0]
    assert 0 < eta[0] <= eta[1] < Wq[0]
    ratio = eta[0]/Wq[1], eta[1]/Wq[0]
    return {**base, 'status': 'SOURCE_ORBIT_CROSSES_BULK_QUANTILES', 'depth_to_quantile_ratio': ratio,
        'finite_to_wall_ratio_universal_upper': (num.root(1/(1-ratio[0]))[0], num.root(1/(1-ratio[1]))[1]),
        'old_fundamental_b_interval': card['b']}


def evaluate(report, pin, sources=None, cache=None):
    p = record.checked(pin)
    profiles, carried, wall, branch, reflection, states = record.source() if sources is None else sources
    num = record.arithmetic()
    N = p['quadrature_cells_per_half']
    qs, rhos = list(map(Q, p['quantiles'])), list(map(Q, p['depth_fractions']))
    assert len(report['roles']) == 60 and len(report['old_quantile_roles']) == 126 and len(report['refinements']) == 4
    width_by = {(x['profile_id'], Q(x['q'])): x for x in wall['widths']}
    expected_roles, expected_joins = [], []
    bases, minima = {}, {}
    nodes_count = cells_count = 0
    if cache is None:
        cache = {}
    for original, refined in zip(profiles, report['refinements'], strict=True):
        assert refined['w'] == original['w'] and refined['source_a'] == original['a']
        left, right = map(Q, refined['refined_a'])
        old_left, old_right = map(Q, original['a'])
        assert old_left <= left < right <= old_right and right-left <= Q(1, 2**96)
        assert type(refined['iterations']) is int and 0 <= refined['iterations'] <= 128
        assert refined['source_minimum_preserved'] is True
        basis = {**original, 'a': refined['refined_a'], 'minimum': refined['minimum']}
        old_minimum = tuple(map(Q, original['minimum']))
        assert old_minimum[0] <= Q(refined['minimum'][0]) <= Q(refined['minimum'][1]) <= old_minimum[1]
        assert set(refined) == {'w', 'source_a', 'refined_a', 'minimum', 'iterations', 'source_minimum_preserved'}
        w = basis['w']
        bases[w] = basis
        cache_key = record.digest(refined)
        if cache_key not in cache:
            minimum = num.certify_source(basis)
            nodes = [num.node(basis, Q(i, 2*N), minimum) for i in range(2*N+1)]
            for outer, inner in zip(carried[w], nodes, strict=True):
                compare(outer, inner, 'source-node')
            cache[cache_key] = minimum, nodes
        minimum, nodes = cache[cache_key]
        minima[w] = minimum
        nodes_count += len(nodes)
        a, b = map(Q, basis['a'])
        gap = 1-2*b, 1-2*a
        for q in qs:
            i = int(4*q*N)
            Wq = nodes[i][0]**2/2, nodes[i][1]**2/2
            wall_integral = integrate(nodes, gap, N, q, (Q(0), Q(0)), num)
            for rho in rhos:
                eta = rho*Wq[0], rho*Wq[1]
                integral = integrate(nodes, gap, N, q, eta, num)
                source_role = report['roles'][len(expected_roles)]
                lo, hi = map(Q, source_role['width_over_epsilon'])
                assert 0 < lo <= hi and (hi-lo)/lo <= Q(p['maximum_width_relative_enclosure'])
                if rho == 0:
                    assert source_role['width_over_epsilon'] == width_by[w, q]['width_over_epsilon']
                    ep, ratio, status = None, (Q(1), Q(1)), 'INFINITE_LINE_LIMIT_NOT_FINITE_NEUMANN'
                else:
                    ep = endpoint_check(source_role['endpoint'], basis, minimum, eta, q, Q(p['maximum_endpoint_bracket_width']), num)
                    ratio = max(Q(1), integral[0]/wall_integral[1]), integral[1]/wall_integral[0]
                    status = 'FINITE_NEUMANN_STATIONARY_WIDTH'
                numeric_strict = Q(source_role['finite_to_wall_width_ratio'][0]) > 1
                cells = N-int(2*q*N)
                cells_count += cells
                expected_roles.append({'role_id': w+':q'+str(q)+':rho'+str(rho), 'w': w, 'q': q, 'rho': rho,
                    'status': status, 'endpoint_depth': eta, 'quantile_potential': Wq, 'endpoint': ep,
                    'width_over_epsilon': integral, 'old_wall_width_over_epsilon': width_by[w, q]['width_over_epsilon'],
                    'finite_to_wall_width_ratio': ratio, 'universal_ratio_upper': num.root(1/(1-rho)),
                    'numeric_strict_inflation': numeric_strict, 'quadrature_cells': cells, 'physical_width_identified': False})
    for card in branch['cards']:
        for q in qs:
            w = card['w']
            expected_joins.append(old_join(card, bases.get(w), minima.get(w), q, p, num))
    counts = {'potentials': len(profiles), 'width_roles': len(expected_roles), 'finite_stationary_profiles': 48,
        'infinite_wall_limit_roles': 12, 'source_integrand_nodes': nodes_count, 'quadrature_cells': cells_count,
        'old_branch_cards': len(branch['cards']), 'old_replication_slots': 126, 'old_quantile_roles': len(expected_joins),
        'old_quantile_statuses': dict(Counter(x['status'] for x in expected_joins)),
        'numeric_strict_inflations': sum(x['numeric_strict_inflation'] for x in expected_roles),
        'source_views': len(states['views']), 'old_state_labels': len(states['source_states']), 'bulk_root_refinements': 4}
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS, 'counts': counts,
        'refinements': report['refinements'], 'roles': expected_roles, 'old_quantile_roles': expected_joins, 'source_views_sha256': record.digest(states['views']),
        'source_states_sha256': record.digest(states['source_states']), 'old_stationary_cards_sha256': record.digest(branch['cards']),
        'old_reflection_result_sha256': record.digest(reflection), 'old_wall_result_sha256': record.digest(wall),
        'units': p['units'], 'limits': p['limits'], 'new_period_or_stiffness_computation': False,
        'all_positive_stiffness_global_minimum_claimed': False, 'physical_validation': False, 'new_measurements': 0,
        'native_admission': False, 'operating_authority': 'none'}
    containments = compare(report, expected)
    return {'counts': counts, 'interval_containments': containments, 'endpoint_brackets_checked': 48,
            'primary_search_rerun': False, 'old_nodes_independently_reconstructed': nodes_count}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    assert record.sha(record.HERE/'results/study.json') == args.study_sha256
    assert all(not getattr(m, '__file__', None) or Path(m.__file__).resolve() not in [record.HERE/'kernel.py', record.HERE/'study.py'] for m in list(sys.modules.values()))
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256})
    checked = evaluate(record.load(record.HERE/'results/study.json'), args.freeze_sha256)
    result = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': args.freeze_sha256,
        'study_sha256': args.study_sha256, **checked, 'primary_kernel_or_study_imported': False,
        'shared': 'Source intervals, Fraction, records, convex quadrature rule and written model algebra', 'physical_validation': False}
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.audit_sha256 and path.read_bytes() == record.encoded(result)
    print(json.dumps({'status': 'PASS', **checked, 'audit_sha256': record.sha(path)}))
