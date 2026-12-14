"""Finite first-integral widths, bulk endpoint inversion and full old-card join."""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
import record

decimal = record.module('_finite_wall_primary_decimal', record.OWNER/'successors/binary-global-v1/interval.py')
I = decimal.I


def out(pair, bits=80):
    a, b = map(Q, pair)
    assert a <= b
    n = 2**bits
    return Q((a*n).__floor__(), n), Q((b*n).__ceil__(), n)


@lru_cache(maxsize=262144)
def root(pair):
    a, b = pair
    assert 0 <= a <= b
    n = 2**112
    low = isqrt(a.numerator*n*n//a.denominator)
    high = isqrt(b.numerator*n*n//b.denominator)
    return Q(low, n), Q(high+(Q(high, n)**2 < b), n)


def free(c, w):
    c = I(c)
    value = c*c.ln()+(1-c)*(1-c).ln()+I(w)*c*(1-c)
    return Q(value.lo), Q(value.hi)


def refine(profile):
    """Tighten a derived bulk-root certificate without changing the old source."""
    left, right = map(Q, profile['a'])
    w = Q(profile['w'])
    original = left, right
    def mu(c):
        c = I(c)
        value = (c/(1-c)).ln()+I(w)*(1-2*c)
        return Q(value.lo), Q(value.hi)
    assert mu(left)[1] < 0 < mu(right)[0]
    iterations = 0
    while right-left > Q(1, 2**96):
        middle = (left+right)/2
        sign = mu(middle)
        if sign[1] < 0:
            left = middle
        elif sign[0] > 0:
            right = middle
        else:
            raise ArithmeticError('bulk root refinement sign unresolved')
        iterations += 1
        assert iterations <= 128
    mid = (left+right)/2
    value = free(mid, w)
    curvature_bound = 1/(left*(1-right))+2*w
    error = curvature_bound*(right-left)**2/8
    minimum = out((value[0]-error, value[1]+error), 128)
    old_minimum = tuple(map(Q, profile['minimum']))
    assert old_minimum[0] <= minimum[0] <= minimum[1] <= old_minimum[1]
    certificate = {'w': profile['w'], 'source_a': profile['a'], 'refined_a': [left, right],
        'minimum': minimum, 'iterations': iterations, 'source_minimum_preserved': True}
    assert original[0] <= left < right <= original[1]
    return {**profile, 'a': [left, right], 'minimum': minimum}, certificate


def quantile_potential(profile, q):
    a, b = map(Q, profile['a'])
    lq, hq = q+(1-2*q)*a, q+(1-2*q)*b
    low, high = free(lq, Q(profile['w'])), free(hq, Q(profile['w']))
    minimum = tuple(map(Q, profile['minimum']))
    return out((low[0]-minimum[1], high[1]-minimum[0]), 112)


def shifted_width(nodes, d, N, q, eta):
    assert N > 0 and len(nodes) == 2*N+1 and 0 < q < Q(1, 2) and (2*q*N).denominator == 1
    assert 0 <= eta[0] <= eta[1]
    start = int(2*q*N)
    inverse = {}
    for j in range(2*start, 2*N+1):
        lo, hi = nodes[j]
        assert 0 < lo <= hi
        if eta == (Q(0), Q(0)):
            g = lo, hi
        else:
            assert lo*lo > 2*eta[1]
            g = root((lo*lo-2*eta[1], hi*hi-2*eta[0]))
        inverse[j] = out((1/g[1], 1/g[0]), 112)
    low = sum((inverse[2*k+1][0] for k in range(start, N)), Q(0))
    high = sum(((inverse[2*k][1]+inverse[2*k+2][1])/2 for k in range(start, N)), Q(0))
    return out((d[0]*low/N, d[1]*high/N)), N-start


def endpoint(profile, eta, q, tolerance):
    assert 0 < eta[0] <= eta[1] and 0 < q < Q(1, 2)
    a, b = map(Q, profile['a'])
    minimum = tuple(map(Q, profile['minimum']))
    w = Q(profile['w'])
    left, right = b, q+(1-2*q)*a
    assert 0 < a <= b < right < Q(1, 2)

    def residual(c):
        f = free(c, w)
        return f[0]-minimum[1]-eta[1], f[1]-minimum[0]-eta[0]

    assert residual(left)[1] < 0 < residual(right)[0]
    iterations = 0
    while right-left > tolerance:
        assert iterations < 80
        middle = (left+right)/2
        r = residual(middle)
        if r[1] < 0:
            left = middle
        elif r[0] > 0:
            right = middle
        else:
            raise ArithmeticError('endpoint sign unresolved before target width')
        iterations += 1
    return {'status': 'FINITE_NEUMANN_ENDPOINT_ENCLOSED', 'lower_composition': [left, right],
            'amplitude_interval': [Q(1, 2)-right, Q(1, 2)-left],
            'left_residual': out(residual(left)), 'right_residual': out(residual(right)),
            'bisection_iterations': iterations, 'stiffness_definition': 'b=2/J(delta)^2 from unchanged exact period integral',
            'numeric_period_or_stiffness_computed': False, 'global_minimum_claimed': False}


def role(profile, nodes, old_width, q, rho, p):
    N = p['quadrature_cells_per_half']
    Wq = quantile_potential(profile, q)
    eta = rho*Wq[0], rho*Wq[1]
    width, cells = shifted_width(nodes, tuple(map(Q, profile['d'])), N, q, eta)
    wall = tuple(map(Q, old_width['width_over_epsilon']))
    assert width[0] > 0 and (width[1]-width[0])/width[0] <= Q(p['maximum_width_relative_enclosure'])
    if rho == 0:
        assert width == wall
        ratio = Q(1), Q(1)
        ep = None
        status = 'INFINITE_LINE_LIMIT_NOT_FINITE_NEUMANN'
    else:
        ep = endpoint(profile, eta, q, Q(p['maximum_endpoint_bracket_width']))
        ratio = out((max(Q(1), width[0]/wall[1]), width[1]/wall[0]))
        status = 'FINITE_NEUMANN_STATIONARY_WIDTH'
    universal = root((1/(1-rho), 1/(1-rho)))
    return {'role_id': profile['w']+':q'+str(q)+':rho'+str(rho), 'w': profile['w'], 'q': q, 'rho': rho,
            'status': status, 'endpoint_depth': eta, 'quantile_potential': Wq, 'endpoint': ep,
            'width_over_epsilon': width, 'old_wall_width_over_epsilon': old_width['width_over_epsilon'],
            'finite_to_wall_width_ratio': ratio, 'universal_ratio_upper': out(universal),
            'numeric_strict_inflation': ratio[0] > 1, 'quadrature_cells': cells,
            'physical_width_identified': False}


def join(card, profile, nodes, q, p):
    base = {'card_id': card['id'], 'w': card['w'], 'delta': card['delta'], 'q': q,
            'source_status': card['status'], 'old_replication_slots': 3,
            'old_card_sha256': record.digest(card), 'old_classification_rewritten': False}
    if card['status'] == 'NO_SYMMETRIC_MONOTONE_ORBIT':
        return {**base, 'status': 'NO_SOURCE_FINITE_ORBIT', 'depth_to_quantile_ratio': None}
    assert profile is not None and Q(card['delta']) > 0
    a = tuple(map(Q, profile['a']))
    lower, upper = [q+(1-2*q)*v for v in a]
    turn = Q(1, 2)-Q(card['delta'])
    if turn > upper:
        return {**base, 'status': 'SOURCE_ORBIT_DOES_NOT_CROSS_BULK_QUANTILES', 'depth_to_quantile_ratio': None}
    if turn >= lower:
        return {**base, 'status': 'UNRESOLVED_QUANTILE_MEMBERSHIP', 'depth_to_quantile_ratio': None}
    f = free(turn, Q(card['w']))
    minimum = tuple(map(Q, profile['minimum']))
    eta = f[0]-minimum[1], f[1]-minimum[0]
    Wq = quantile_potential(profile, q)
    assert 0 < eta[0] <= eta[1] < Wq[0]
    rho = out((eta[0]/Wq[1], eta[1]/Wq[0]))
    bound = root((1/(1-rho[0]), 1/(1-rho[1])))
    return {**base, 'status': 'SOURCE_ORBIT_CROSSES_BULK_QUANTILES', 'depth_to_quantile_ratio': rho,
            'finite_to_wall_ratio_universal_upper': out(bound), 'old_fundamental_b_interval': card['b']}
