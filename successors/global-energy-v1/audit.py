"""Independent series coefficients and Monge divide-and-conquer Bellman audit."""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
import hashlib
import struct
import time
import record

INF = 1 << 62


@lru_cache(None)
def logarithm(value):
    value = Q(value)
    if value <= 0:
        raise ValueError('audit logarithm domain')
    power = 0
    while value < 1:
        value *= 2; power -= 1
    while value >= 2:
        value /= 2; power += 1
    def integrate(z):
        term, total = z, Q(0)
        for j in range(32):
            total += term/(2*j+1); term *= z*z
        return 2*total, 2*total+2*term/(65*(1-z*z))
    lo, hi = integrate((value-1)/(value+1)); two = integrate(Q(1, 3))
    a, b = (power*two[0], power*two[1]) if power >= 0 else (power*two[1], power*two[0])
    return lo+a, hi+b


@lru_cache(None)
def pi_upper():
    bounds = []
    for x in [Q(1, 2), Q(1, 3)]:
        total, term = Q(0), x
        for j in range(64):
            total += term/(2*j+1); term *= -x*x
        other = total+term/129
        bounds.append(max(total, other))
    return 4*sum(bounds)


@lru_cache(None)
def costs(w, b, n, k, scale):
    d = max(Q(0), 2*w-4); nodes = []
    for j in range(k):
        center = Q(2*j+1, 2*k); radius = Q(1, 2*k)
        p, q = logarithm(2*center), logarithm(2-2*center)
        value = center*p[0]+(1-center)*q[0]-w*(center-Q(1, 2))**2
        derivative = logarithm(center/(1-center)); shift = w*(2*center-1)
        magnitude = max(abs(derivative[0]-shift), abs(derivative[1]-shift))
        lower = value-magnitude*radius-d*radius**2/2
        nodes.append((lower*scale/n).__floor__())
    effective = b-d/Q(n*n)
    a = (scale*effective*n/(2*pi_upper()**2*k*k)).__floor__() if effective > 0 else None
    return tuple(nodes), a


def convolution(values, a):
    if not values or min(values) == INF or a < 0:
        raise ValueError('audit min convolution domain')
    k = len(values); answer = [None]*k
    def solve(left, right, first, last):
        if left > right:
            return
        middle = (left+right)//2
        def cost(j):
            return values[j]+a*max(0, abs(middle-j)-1)**2
        best = min(range(first, last+1), key=lambda j: (cost(j), j))
        answer[middle] = cost(best)
        solve(left, middle-1, first, best); solve(middle+1, right, best, last)
    solve(0, k-1, 0, k-1)
    return answer


def dynamic(nodes, a, n):
    k = len(nodes); matrix = [[INF]*k for _ in range(k)]
    for j in range(k):
        matrix[j][j] = nodes[j]
    levels = []
    for i in range(1, n+1):
        digest = hashlib.sha256()
        for row in matrix:
            digest.update(struct.pack('>'+str(k)+'q', *row))
        levels.append({'blocks': i, 'resource_rows': len(matrix),
            'finite_states': sum(x != INF for row in matrix for x in row), 'table_sha256': digest.hexdigest()})
        if i == n:
            break
        next_rows = [[INF]*k for _ in range((i+1)*(k-1)+1)]
        for s, old in enumerate(matrix):
            minimum = convolution(old, a)
            for j in range(k):
                next_rows[s+j][j] = minimum[j]+nodes[j]
        matrix = next_rows
    low, high = n*k//2-n, n*k//2
    admitted = [(v, s, j) for s in range(max(0, low), min(len(matrix)-1, high)+1) for j, v in enumerate(matrix[s]) if v != INF]
    energy, s, j = min(admitted)
    return {'lower_integer': energy, 'terminal_sum_range': [low, high], 'minimizing_terminal': [s, j],
            'terminal_states': len(admitted), 'levels': levels}


def verify(report, freeze, study_pin):
    began = time.monotonic(); protocol = record.checked(freeze); parent = record.load(record.OWNER / protocol['parent_report'])
    eligible = [c for c in parent['cards'] if c['status'] == 'STATIONARY_BRANCH']
    refusals = [{'id': c['id'], 'status': c['status']} for c in parent['cards'] if c['status'] != 'STATIONARY_BRANCH']
    if report['limits'] != protocol['limits'] or report['source_family_refusals'] != refusals or len(report['rows']) != 57 or len(report['profiles']) != 19:
        raise ValueError('source/scope/denominator mismatch')
    rows, profiles = [], []; scale = protocol['integer_scale']
    for i, card in enumerate(eligible):
        local = []; w = Q(card['w']); b = list(map(Q, card['b']))
        for index, (n, k) in enumerate(protocol['resolutions']):
            supplied = report['rows'][3*i+index]; nodes, a = costs(w, b[0], n, k, scale)
            if supplied['node_lower_integers'] != list(nodes) or supplied['pair_lower_integer'] != a:
                raise ValueError('independent integer coefficient mismatch')
            dp = dynamic(nodes, a, n) if a is not None else {'lower_integer': n*min(nodes), 'levels': [], 'terminal_sum_range': None, 'minimizing_terminal': None, 'terminal_states': 0}
            lower = Q(dp['lower_integer'], scale)
            row = {'id': card['id']+':N'+str(n)+':K'+str(k), 'parent_id': card['id'], 'w': card['w'], 'b_interval': card['b'],
                'blocks': n, 'bins': k, 'node_lower_integers': list(nodes), 'pair_lower_integer': a,
                'status': 'COERCIVE_BLOCK_RELAXATION' if a is not None else 'BULK_ONLY_NONCOERCIVE_GRID',
                'global_lower_energy': str(lower), **dp}
            if row != supplied:
                raise ValueError('full Bellman relaxation row mismatch: '+row['id'])
            rows.append(row); local.append(lower)
            if time.monotonic()-began > protocol['phase_wall_seconds']:
                raise ValueError('audit wall cap')
        lower, upper = max(local), Q(card['energy_change'][1])
        profiles.append({'id': card['id'], 'w': card['w'], 'delta': card['delta'], 'b_interval': card['b'],
            'parent_profile_energy_interval': card['energy_change'], 'global_lower_energy': str(lower),
            'best_admissible_upper_energy': str(min(Q(0), upper)), 'profile_suboptimality_gap_upper': str(upper-lower),
            'global_energy_bracket_width': str(min(Q(0), upper)-lower), 'fundamental_global_minimum_status': 'NOT_DETERMINED'})
    summary = {'parent_cards': len(parent['cards']), 'eligible_profiles': len(profiles), 'source_family_refusals': len(refusals),
        'relaxation_rows': len(rows), 'coercive_rows': sum(r['pair_lower_integer'] is not None for r in rows),
        'bulk_only_rows': sum(r['pair_lower_integer'] is None for r in rows),
        'Bellman_level_digests': sum(len(r['levels']) for r in rows),
        'Bellman_finite_states': sum(l['finite_states'] for r in rows for l in r['levels']), 'new_measurements': 0}
    expected = {'version': record.VERSION, 'freeze_sha256': freeze, 'parent_report_sha256': record.sha(record.OWNER / protocol['parent_report']),
        'rows': rows, 'profiles': profiles, 'source_family_refusals': refusals, 'summary': summary, 'limits': protocol['limits']}
    if report != expected:
        raise ValueError('complete global-energy report mismatch')
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': freeze, 'study_sha256': study_pin, 'summary': summary,
        'all_integer_coefficients_reconstructed': True, 'all_reachable_Bellman_states_reconstructed': True,
        'primary_modules_imported': False, 'shared_variational_theory_and_parent_enclosures': True,
        'formal_proof_checker': False, 'exact_global_minimizer_identified': False, 'physical_validation': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('action', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True); p.add_argument('--audit-sha256'); a = p.parse_args()
    path = record.STAGE / 'results/audit.json'; study = record.STAGE / 'results/study.json'
    if record.sha(study) != a.study_sha256:
        raise ValueError('external study pin mismatch')
    if a.action == 'replay' and (not a.audit_sha256 or record.sha(path) != a.audit_sha256):
        raise ValueError('external audit pin mismatch')
    result = verify(record.load(study), a.freeze_sha256, a.study_sha256)
    if a.action == 'capture':
        record.write(path, result)
    elif path.read_bytes() != record.encoded(result):
        raise ValueError('exact first-audit replay mismatch')
    print({'status': 'PASS', 'audit_sha256': record.sha(path), 'summary': result['summary']})
