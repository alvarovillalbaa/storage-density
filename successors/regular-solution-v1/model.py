"""Rational bulk regular-solution hull, reduced voltage and shape-work bounds."""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt


def outward(interval, bits=64):
    if interval == [0, 0]: return [Q(0)]*2
    scale = 2**bits
    return [Q(interval[0].numerator*scale//interval[0].denominator-1, scale), Q(-((-interval[1].numerator*scale)//interval[1].denominator)+1, scale)]


def add(a, b): return [a[0]+b[0], a[1]+b[1]]
def sub(a, b): return [a[0]-b[1], a[1]-b[0]]
def neg(a): return [-a[1], -a[0]]
def scale(a, q): return [q*a[0], q*a[1]] if q >= 0 else [q*a[1], q*a[0]]


def log_unit(r):
    if not 1 <= r <= 2: raise ValueError('binary logarithm unit domain')
    z = (r-1)/(r+1); n = 32
    total = 2*sum((z**(2*k+1)/Q(2*k+1) for k in range(n)), Q(0))
    tail = 2*z**(2*n+1)/(Q(2*n+1)*(1-z*z))
    return [total, total+tail]


@lru_cache(maxsize=8192)
def log(q):
    if q <= 0: raise ValueError('positive logarithm argument')
    r, power = q, 0
    while r < 1: r *= 2; power -= 1
    while r >= 2: r /= 2; power += 1
    if abs(power) > 128: raise ValueError('bounded logarithm range')
    return add(log_unit(r), scale(log_unit(Q(2)), Q(power)))


def free(x, w, bits=64):
    if not 0 <= x <= 1 or w < 0: raise ValueError('composition/interaction domain')
    if x in (0, 1): return [Q(0), Q(0)]
    x = min(x, 1-x)
    value = add(add(scale(log(x), x), scale(log(1-x), 1-x)), [w*x*(1-x)]*2)
    return outward(value, bits)


def mu(x, w, bits=64):
    if not 0 < x < 1 or w < 0: raise ValueError('finite chemical potential domain')
    return outward(add(log(x/(1-x)), [w*(1-2*x)]*2), bits)


def query(x, w):
    m = mu(x, w, 90)
    status = 'NEGATIVE' if m[1] < 0 else 'POSITIVE' if m[0] > 0 else 'ZERO' if m == [0, 0] else 'UNRESOLVED'
    return {'x': x, 'mu_interval': m, 'sign': status}


def sqrt_interval(q):
    if q < 0: raise ValueError('nonnegative square root')
    s = 2**80; n = isqrt((q.numerator*s*s)//q.denominator); low = Q(n, s)
    return [low, low if low*low == q else Q(n+1, s)]


def profile(w, protocol):
    if w < 0: raise ValueError('nonnegative interaction')
    if w <= 2: return {'w': w, 'status': 'CONVEX_HOMOGENEOUS', 'binodal': None, 'spinodal': None, 'minimum_certificate': None, 'queries': []}
    lo, hi = Q(protocol['binodal_initial_lower']), Q(protocol['binodal_initial_upper'])
    queries = [query(lo, w), query(hi, w)]
    if [q['sign'] for q in queries] != ['NEGATIVE', 'POSITIVE']: raise ValueError('binodal global bracket')
    for _ in range(protocol['maximum_bisections']):
        if hi-lo <= Q(protocol['binodal_width_max']): break
        mid = (lo+hi)/2; q = query(mid, w); queries.append(q)
        if q['sign'] == 'NEGATIVE': lo = mid
        elif q['sign'] == 'POSITIVE': hi = mid
        else: raise ValueError('unresolved off-center root query')
    if hi-lo > Q(protocol['binodal_width_max']): raise ValueError('binodal query cap')
    mid = (lo+hi)/2; fm = free(mid, w, 90)
    mbox = add([log(lo/(1-lo))[0], log(hi/(1-hi))[1]], [w*(1-2*hi), w*(1-2*lo)])
    M = outward([max(abs(v) for v in mbox)]*2, 90)[1]
    minimum = outward([fm[0]-M*(hi-lo)/2, fm[1]])
    root = sqrt_interval(1-2/w)
    spin_low = outward([(1-root[1])/2, (1-root[0])/2])
    return {'w': w, 'status': 'BULK_TWO_PHASE_HULL', 'binodal': [[lo, hi], [1-hi, 1-lo]],
        'spinodal': [spin_low, [1-spin_low[1], 1-spin_low[0]]],
        'minimum_certificate': {'midpoint_x': mid, 'midpoint_free_energy': fm, 'absolute_mu_bound': M, 'minimum_free_energy': minimum}, 'queries': queries}


def location(x, p):
    if p['binodal'] is None: return 'HOMOGENEOUS_EQUILIBRIUM'
    a, b = p['binodal']
    if x < a[0] or x > b[1]: return 'HOMOGENEOUS_EQUILIBRIUM'
    if a[1] < x < b[0]: return 'TWO_PHASE_LEVER_RULE'
    return 'UNRESOLVED_BINODAL_BOUNDARY'


def energy(x, p):
    f = free(x, p['w']); loc = location(x, p)
    if loc == 'HOMOGENEOUS_EQUILIBRIUM': return f, f, [Q(0)]*2, loc
    if loc == 'TWO_PHASE_LEVER_RULE':
        minimum = p['minimum_certificate']['minimum_free_energy']
        return f, minimum, sub(f, minimum), loc
    raise ValueError('unresolved equilibrium energy')


def state(x, p):
    w = p['w']; f, hull, gap, loc = energy(x, p); m = mu(x, w); lever = None; checks = []
    if loc == 'TWO_PHASE_LEVER_RULE':
        fractions = []
        for a in p['binodal'][0]:
            fraction = (1-a-x)/(1-2*a); fractions.append(fraction)
            checks.append({'alpha_x': a, 'beta_x': 1-a, 'alpha_fraction': fraction,
                           'composition_residual': fraction*a+(1-fraction)*(1-a)-x})
        lever = [min(fractions), max(fractions)]
    curvature = 1/(x*(1-x))-2*w
    curvature_status = 'POSITIVE' if curvature > 0 else 'NEGATIVE' if curvature < 0 else 'ZERO'
    eq_mu = [Q(0)]*2 if lever is not None else m
    return {'w': w, 'x': x, 'location': loc, 'homogeneous_free_energy': f, 'equilibrium_free_energy': hull,
        'homogeneous_mu': m, 'equilibrium_mu': eq_mu, 'homogeneous_reduced_voltage': neg(m), 'equilibrium_reduced_voltage': neg(eq_mu),
        'homogeneous_curvature': curvature, 'curvature_status': curvature_status, 'convexification_gap': gap,
        'alpha_fraction': lever, 'lever_endpoint_checks': checks,
        'gap_status': 'ZERO' if gap == [0, 0] else 'POSITIVE' if gap[0] > 0 else 'UNRESOLVED'}


def difference_f(x1, x2, p):
    if x1 == x2 or x1+x2 == 1: return [Q(0)]*2
    return sub(free(x2, p['w']), free(x1, p['w']))


def work(x1, x2, p):
    if not 0 <= x1 < x2 <= 1: raise ValueError('ordered work endpoints')
    f1, e1, g1, l1 = energy(x1, p); f2, e2, g2, l2 = energy(x2, p)
    hom = neg(difference_f(x1, x2, p))
    if x1+x2 == 1 or l1 == l2 == 'TWO_PHASE_LEVER_RULE': eq = [Q(0)]*2
    else: eq = neg(sub(e2, e1))
    if x1+x2 == 1 or g1 == g2 == [0, 0]: change = [Q(0)]*2
    elif l1 == l2 == 'TWO_PHASE_LEVER_RULE': change = difference_f(x1, x2, p)
    else: change = sub(g2, g1)
    status = 'ZERO' if change == [0, 0] else 'POSITIVE' if change[0] > 0 else 'NEGATIVE' if change[1] < 0 else 'UNRESOLVED'
    return {'w': p['w'], 'x1': x1, 'x2': x2, 'endpoint_locations': [l1, l2], 'homogeneous_shape_work': hom,
        'equilibrium_shape_work': eq, 'equilibrium_minus_homogeneous': change, 'change_status': status,
        'reference_voltage_and_site_inventory_unspecified': True}


def compositions(inputs):
    g = inputs['composition_grid']; lo, hi = g['integer_numerators']
    return sorted({Q(i, g['uniform_denominator']) for i in range(lo, hi+1)}|set(map(Q, g['additional'])))
