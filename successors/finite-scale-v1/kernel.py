"""Whole-cell regularized periods and exact finite spatial scaling."""
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial, isqrt
import record

old = record.module('_finite_scale_primary_decimal', record.OWNER/'successors/binary-global-v1/interval.py')
machin = record.module('_finite_scale_primary_pi', record.OWNER/'successors/stationary-branch-v1/numeric.py')
I = old.I


def out(pair, bits=112):
    a, b = map(Q, pair)
    assert a <= b
    n = 2**bits
    return Q((a*n).__floor__(), n), Q((b*n).__ceil__(), n)


def box(pair):
    a, b = [I(Q(v)) for v in pair]
    return I(a.lo, b.hi)


@lru_cache(maxsize=1)
def pi():
    return out(machin.pi_bounds(), 128)


def root(pair):
    a, b = pair
    assert 0 <= a <= b
    n = 2**128
    lo = isqrt(a.numerator*n*n//a.denominator)
    hi = isqrt(b.numerator*n*n//b.denominator)
    return Q(lo, n), Q(hi+(Q(hi, n)**2 < b), n)


@lru_cache(maxsize=32768)
def angle(x):
    assert 0 <= x <= 1
    if x in (0, 1):
        return Q(x), Q(x)
    theta = box(pi())*I(x/2)
    z = theta.square()
    h = I(Q(-1, factorial(63)))
    for k in reversed(range(31)):
        h = I(Q((-1)**k, factorial(2*k+1)))+z*h
    sn = theta*h
    tail = I(Q(2**65, factorial(65)))
    sn = sn+I(-tail.hi, tail.hi)
    square = sn.square()
    return out((max(Q(0), Q(square.lo)), min(Q(1), Q(square.hi))), 128)


@lru_cache(maxsize=32768)
def free(c, w):
    c = I(c)
    f = c*c.ln()+(1-c)*(1-c).ln()+I(w)*c*(1-c)
    return Q(f.lo), Q(f.hi)


@lru_cache(maxsize=32768)
def K(w, delta):
    assert 0 <= delta < Q(1, 2)
    if delta == 0:
        return w-2, w-2
    u = I(delta)
    result = I(w)-((1+2*u)/(1-2*u)).ln()/(2*u)
    return out((Q(result.lo), Q(result.hi)))


@lru_cache(maxsize=131072)
def point_D(w, delta, v):
    assert w > 2 and 0 <= delta < Q(1, 2) and 0 <= v <= 1
    k = K(w, delta)
    assert k[0] > 0
    if v == 1 or delta == 0:
        return k
    u = I(delta)*box(root((v, v)))
    mean_upper = K(w, Q(u.lo))[1]
    low, high = k[0], mean_upper
    if 1-v >= Q(1, 2**48):
        c = I(Q(1, 2))-u
        f = c*c.ln()+(1-c)*(1-c).ln()+I(w)*c*(1-c)
        end = box(free(Q(1, 2)-delta, w))
        value = (f-end)/I(delta*delta*(1-v))
        low, high = max(low, Q(value.lo)), min(high, Q(value.hi))
    assert 0 < low <= high
    return out((low, high))


def D(w, delta, x):
    a, b = delta
    v = angle(x)
    return point_D(w, b, v[1])[0], point_D(w, a, v[0])[1]


def coefficients(w, delta):
    a, b = delta
    assert 0 <= a <= b < Q(1, 2)
    k = K(w, b)
    assert k[0] > 0
    r = 4*b*b
    if b == 0:
        return {'K_min': k, 'a': (Q(0), Q(0)), 'b': (Q(0), Q(0))}
    H = (w-k[1])/2, (w-k[0])/2
    A1 = 1/(1-r)-H[1], 1/(1-r)-H[0]
    A2 = r/(1-r)**2-Q(3, 2)*A1[1], r/(1-r)**2-Q(3, 2)*A1[0]
    assert 0 < A1[0] <= A1[1] and 0 < A2[0] <= A2[1]
    return {'K_min': k, 'a': out((A1[0]/2, A1[1]/2)), 'b': out((A2[0]/3, A2[1]/3))}


def local_derivatives(w, delta_hi, v, dlow, constants):
    a, b = constants['a'][1], constants['b'][1]
    if delta_hi == 0 or 1-v < Q(1, 2**24):
        return a, b
    u = root((v, v))
    k_high = K(w, delta_hi*u[0])[1]
    k_low = K(w, delta_hi*u[1])[0]
    local_a = (k_high-dlow)/(1-v)
    assert local_a >= 0
    local_a = min(a, local_a)
    r = 4*delta_hi**2
    Kprime_high = -2*r/3 if v == 0 else -(1/(1-r*v)-(w-k_low)/2)/v
    local_b = (2*local_a+Kprime_high)/(1-v)
    assert local_b >= 0
    return out((Q(0), local_a))[1], out((Q(0), min(b, local_b)))[1]


def leaf(w, delta, constants, left, right):
    assert 0 <= left < right <= 1
    d = D(w, delta, right)[0]
    rd = root((d, d))[0]
    a, b = local_derivatives(w, delta[1], angle(right)[1], d, constants)
    p2 = pi()[1]**2
    fv = a/(2*d*rd)
    fvv = 3*a*a/(4*d*d*rd)+b/(2*d*rd)
    M = out((Q(0), p2*(fvv/4+fv/2)*(1+Q(1, 2**40))))[1]
    middle = (left+right)/2
    md = D(w, delta, middle)
    rt = root(md)
    fm = 1/rt[1], 1/rt[0]
    h = right-left
    error = M*h**3/24
    return out((max(Q(0), h*fm[0]-error), h*fm[1]+error))


def integrate(w, delta, p):
    constants = coefficients(w, delta)
    N = p['initial_cells']
    pending = [(Q(i, N), Q(i+1, N), 0) for i in reversed(range(N))]
    leaves = []
    while pending:
        left, right, depth = pending.pop()
        integral = leaf(w, delta, constants, left, right)
        if integral[0] > 0 and integral[1]-integral[0] <= Q(p['local_relative_period_target'])*integral[0]:
            leaves.append([left, right, integral[0], integral[1]])
        else:
            assert depth < p['maximum_depth'], 'period depth cap'
            mid = (left+right)/2
            pending.extend([(mid, right, depth+1), (left, mid, depth+1)])
        assert len(leaves)+len(pending) <= p['maximum_cells_per_job'], 'period cell cap'
    J = sum((x[2] for x in leaves), Q(0)), sum((x[3] for x in leaves), Q(0))
    assert 0 < J[0] <= J[1] and (J[1]-J[0])/J[0] <= Q(p['local_relative_period_target'])
    return constants, leaves, out(J)


def scale(w, J):
    pl, ph = pi()
    two = root((Q(2), Q(2)))
    a, b = J
    period = out((pl*a/two[1], ph*b/two[0]))
    epsilon = out((1/period[1], 1/period[0]))
    stiffness = out((2/b**2, 2/a**2))
    gate = (w-2)/2
    classification = 'GLOBAL_MINIMUM_BY_REFLECTION' if stiffness[0] >= gate else 'BELOW_REFLECTION_GATE_CLASS_ONLY' if stiffness[1] < gate else 'UNRESOLVED_REFLECTION_GATE'
    return {'J': J, 'travel_integral': period, 'reflected_cycle_over_epsilon': out((2*period[0], 2*period[1])), 'epsilon': epsilon, 'b': stiffness,
        'reflection_gate': gate, 'global_status': classification}


def finite_width(source, scales, p):
    e, old_width = scales['epsilon'], tuple(map(Q, source['width_over_epsilon']))
    width = out((e[0]*old_width[0], e[1]*old_width[1]))
    assert 0 < width[0] <= width[1] < 1
    assert (width[1]-width[0])/width[0] <= Q(p['maximum_width_relative_enclosure'])
    return {'unit_domain_width': width, 'left_quantile_position': out(((1-width[1])/2, (1-width[0])/2)),
        'right_quantile_position': out(((1+width[0])/2, (1+width[1])/2)),
        'finite_to_wall_width_ratio': source['finite_to_wall_width_ratio'], 'physical_length_identified': False}
