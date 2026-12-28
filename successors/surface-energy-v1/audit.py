"""Independent integer-series node enclosures and exact all-field certificates."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from pathlib import Path
import json
import sys
import time
import record

SCALE = 2**192


def ceildiv(a, b):
    return -((-a)//b)


def unitlog(q):
    assert 1 <= q <= 2
    z = (q-1)/(q+1)
    lo, hi = (z*SCALE).__floor__(), (z*SCALE).__ceil__()
    z2lo, z2hi = lo*lo//SCALE, ceildiv(hi*hi, SCALE)
    powerlo, powerhi = lo, hi
    low = high = 0
    for j in range(96):
        odd = 2*j+1
        low += 2*(powerlo//odd)
        high += 2*ceildiv(powerhi, odd)
        powerlo, powerhi = powerlo*z2lo//SCALE, ceildiv(powerhi*z2hi, SCALE)
    high += ceildiv(2*powerhi*SCALE, 193*(SCALE-z2hi))
    return Q(low, SCALE), Q(high, SCALE)


@lru_cache(maxsize=32768)
def logarithm(q):
    assert q > 0
    r, e = q, 0
    while r < 1:
        r *= 2
        e -= 1
    while r > 2:
        r /= 2
        e += 1
    assert abs(e) <= 128
    v, ln2 = unitlog(r), unitlog(Q(2))
    return (v[0]+e*ln2[0], v[1]+e*ln2[1]) if e >= 0 else (v[0]+e*ln2[1], v[1]+e*ln2[0])


def free(q, w):
    if q in (0, 1):
        return Q(0), Q(0)
    assert 0 < q < 1
    a, b = logarithm(q), logarithm(1-q)
    return q*a[0]+(1-q)*b[0]+w*q*(1-q), q*a[1]+(1-q)*b[1]+w*q*(1-q)


def root(q):
    assert q >= 0
    n = isqrt(q.numerator*SCALE*SCALE//q.denominator)
    a = Q(n, SCALE)
    return a, a if a*a == q else Q(n+1, SCALE)


def pi():
    def atan(q):
        total = sum(((-1)**j*q**(2*j+1)/(2*j+1) for j in range(64)), Q(0))
        return total, total+q**129/129
    a, b = atan(Q(1, 5)), atan(Q(1, 239))
    return 16*a[0]-4*b[1], 16*a[1]-4*b[0]


def inside(outer, inner):
    a, b = map(Q, outer)
    assert a <= inner[0] <= inner[1] <= b


def rounded(lo, hi):
    s = 2**80
    return [str(Q((lo*s).__floor__(), s)), str(Q((hi*s).__ceil__(), s))]


def certify_source(profile):
    w = Q(profile['w'])
    a, b = map(Q, profile['a'])
    assert 0 < a < b < Q(1, 2) and w > 2
    for x, sign in [(a, -1), (b, 1)]:
        lg = logarithm(x/(1-x))
        mu = [v+w*(1-2*x) for v in lg]
        assert mu[1] < 0 if sign < 0 else mu[0] > 0
    mid = (a+b)/2
    fm = free(mid, w)
    # Taylor with f'(actual root)=0 and a uniform f'' bound on the bracket.
    M = 1/(a*(1-b))+2*w
    err = M*(b-a)**2/8
    fa = fm[0]-err, fm[1]+err
    inside(profile['minimum'], fa)
    center = free(Q(1, 2), w)
    inside(profile['barrier'], (center[0]-fa[1], center[1]-fa[0]))
    return fa


def node(profile, t, fa):
    if t == 0:
        return Q(0), Q(0)
    a, b = map(Q, profile['a'])
    lo, hi = a*(1-t)+t/2, b*(1-t)+t/2
    assert lo >= b and hi <= Q(1, 2)
    fl, fh = free(lo, Q(profile['w'])), free(hi, Q(profile['w']))
    return root(max(Q(0), 2*(fl[0]-fa[1])))[0], root(max(Q(0), 2*(fh[1]-fa[0])))[1]


def integrate(nodes, d, count, start):
    low = Q(0)
    high = Q(0)
    for i in range(start, count):
        low += (Q(nodes[2*i][0])+Q(nodes[2*i+2][0]))/2
        high += Q(nodes[2*i+1][1])
    return rounded(low*d[0]/count, high*d[1]/count)


def profile_check(r, source, p):
    assert r['w'] == source['w'] and r['a'] == source['a'] and r['barrier'] == source['barrier']
    fa = certify_source(source)
    body = record.read(r['integrand_binding'])
    M = p['quadrature_cells_per_half']
    assert body['w'] == source['w'] and len(body['nodes']) == 2*M+1
    for i, carried in enumerate(body['nodes']):
        inside(carried, node(source, Q(i, 2*M), fa))
    assert body['nodes'][0] == ['0', '0']
    a, b = map(Q, source['a'])
    d = [1-2*b, 1-2*a]
    assert list(map(Q, r['d'])) == d
    expected = integrate(body['nodes'], d, M, 0)
    assert r['J'] == expected
    lo, hi = map(Q, expected)
    assert lo > 0 and (hi-lo)/lo <= Q(p['maximum_integral_relative_width'])
    assert set(r['truncated_J']) == set(map(str, p['resolution_levels']))
    for N in p['resolution_levels']:
        assert M*2 % N == 0 and r['truncated_J'][str(N)] == integrate(body['nodes'], d, M, 2*M//N)
    return body


def finite_check(r, view, profile, pi_box):
    N = r['N']
    assert r['role_id'] == view['view_id']+':N'+str(N) and r['view_id'] == view['view_id']
    cap = Q(view['width_cap_lower'])
    epsilon = cap**2/N**4
    assert Q(r['epsilon']) == epsilon
    pl, ph = map(Q, pi_box)
    assert r['b_exact_definition'] == 'pi^2*epsilon^2'
    assert r['b_interval'] == rounded(pl**2*epsilon**2, ph**2*epsilon**2)
    width = cap/N**2
    assert Q(r['transition_width_upper']) == width < cap and ph*epsilon < cap
    assert Q(r['minimum_plateau_length_lower']) == cap/2-width/2 > 0 and r['inventory_residual'] == '0'
    B = Q(profile['barrier'][0])
    forcing = max(Q(0), B*(2*cap/N**2-Q(1, N**4)))
    crossing = epsilon*Q(profile['truncated_J'][str(N)][0])
    assert Q(r['avoid_one_well_energy_lower']) == forcing and Q(r['cross_both_wells_energy_lower']) == crossing
    lower, upper = Q(r['all_field_energy_excess_lower']), Q(r['regularized_trial_energy_excess_upper'])
    assert lower == min(forcing, crossing) and 0 <= lower <= upper
    # Check the proposed radical ceiling by exact squaring, independently of Decimal.sqrt.
    proposed = (upper/epsilon-Q(profile['J'][1]))/Q(profile['d'][1])
    assert proposed >= 0 and proposed*proposed >= 2*epsilon
    assert r['infimum_excess_over_sqrt_b'] == rounded(lower/(ph*epsilon), upper/(pl*epsilon))
    assert r['old_recovery_coefficient_upper'] == view['recovery_coefficient_upper']
    assert r['old_recovery_upper_strictly_improved'] == (Q(r['infimum_excess_over_sqrt_b'][1]) < Q(view['recovery_coefficient_upper']))
    assert r['lower_bound_branch'] == ('CROSSING' if crossing <= forcing else 'AVOIDANCE')
    assert r['stationary_optimizer_computed'] is False


def verify(d, p):
    assert all(not getattr(m, '__file__', None) or Path(m.__file__).resolve() not in {record.HERE/'kernel.py', record.HERE/'study.py'} for m in list(sys.modules.values()))
    began = time.monotonic()
    assert d['status'] == 'PASS' and d['version'] == record.VERSION and d['parent_pins'] == record.PINS and d['limits'] == p['limits']
    assert d['sharp_limit_theorem'] == p['sharp_limit_theorem']
    data = record.cohort()
    assert d['cohort'] == data and len(d['profiles']) == 4 and len(d['views']) == 147 and len(d['finite_roles']) == 180
    inside(d['pi_interval'], pi())
    pl, ph = map(Q, d['pi_interval'])
    bodies = []
    for r, source in zip(d['profiles'], data['profiles'], strict=True):
        bodies.append(profile_check(r, source, p))
        assert r['surface_coefficient_over_sqrt_b'] == rounded(Q(r['J'][0])/ph, Q(r['J'][1])/pl)
    by_w = {r['w']: r for r in d['profiles']}
    i = 0
    for v, old in zip(d['views'], data['views'], strict=True):
        assert all(v[k] == old[k] for k in ['view_id', 'w', 'mean', 'source_state_ids'])
        mixed = old['H1_attainment'] == 'INFIMUM_NOT_ATTAINED'
        assert v['coexistence_interior'] == mixed and v['positive_b_uniform_unique_global'] == (not mixed)
        assert v['sharp_limit_over_sqrt_b'] == (by_w[v['w']]['surface_coefficient_over_sqrt_b'] if mixed else ['0', '0'])
        expected = []
        if mixed:
            for N in p['resolution_levels']:
                r = d['finite_roles'][i]
                assert r['N'] == N
                finite_check(r, old, by_w[v['w']], d['pi_interval'])
                expected.append(r['role_id'])
                i += 1
        assert v['finite_role_ids'] == expected
    assert i == 180
    roles = d['finite_roles']
    expected_counts = {'parameter_views': 147, 'old_state_labels_preserved': 1470, 'interior_coexistence_views': 60, 'uniform_global_views': 87,
        'interface_integrals': 4, 'integrand_nodes': sum(len(b['nodes']) for b in bodies), 'concave_quadrature_cells': 4*p['quadrature_cells_per_half'],
        'finite_stiffness_roles': 180, 'strictly_tighter_old_upper_bounds': sum(r['old_recovery_upper_strictly_improved'] for r in roles),
        'positive_all_field_lowers': sum(Q(r['all_field_energy_excess_lower']) > 0 for r in roles),
        'lower_branches': dict(Counter(r['lower_bound_branch'] for r in roles)),
        'canonical_integrand_bytes': sum(r['integrand_binding']['canonical_bytes'] for r in d['profiles']),
        'gzip_integrand_bytes': sum(r['integrand_binding']['gzip_bytes'] for r in d['profiles'])}
    assert d['counts'] == expected_counts and expected_counts['canonical_integrand_bytes'] <= p['maximum_total_canonical_integrand_bytes']
    assert time.monotonic()-began < p['phase_wall_seconds']
    return {'status': 'PASS', 'version': record.VERSION, 'study_sha256': record.hashlib.sha256(record.encoded(d)).hexdigest(),
        'counts': expected_counts, 'integer_logarithm_terms': 96, 'integer_bits': 192, 'primary_kernel_imported': False,
        'all_node_enclosures_independently_contained': True, 'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    assert record.sha(record.HERE / 'results/study.json') == a.study_sha256
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-audit-attempt.json', {'freeze_sha256': a.freeze_sha256, 'study_sha256': a.study_sha256, 'preserve_on_failure': True})
    d = verify(record.load(record.HERE / 'results/study.json'), p)
    target = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.write(target, d)
    else:
        assert record.sha(target) == a.audit_sha256 and target.read_bytes() == record.encoded(d)
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(target), 'counts': d['counts']}))
