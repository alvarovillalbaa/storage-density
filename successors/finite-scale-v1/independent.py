"""Independent 192-bit integer trig/log period values and cell error bounds."""
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial
import record

S = 2**192
num = record.integer()


@lru_cache(maxsize=1)
def pi():
    return num.pi()


def outward(pair, bits=160):
    n = 2**bits
    return Q((pair[0]*n).__floor__(), n), Q((pair[1]*n).__ceil__(), n)


@lru_cache(maxsize=1)
def pi_bounds():
    return outward(pi(), 192)


def ceildiv(a, b):
    return -((-a)//b)


def ints(pair):
    return (pair[0]*S).__floor__(), (pair[1]*S).__ceil__()


def multiply(a, b):
    products = [x*y for x in a for y in b]
    return min(products)//S, ceildiv(max(products), S)


@lru_cache(maxsize=32768)
def angle(x):
    assert 0 <= x <= 1
    if x in (0, 1):
        return Q(x), Q(x)
    bounds = pi_bounds()
    theta = ints((bounds[0]*x/2, bounds[1]*x/2))
    square = multiply(theta, theta)
    h = ints((Q(-1, factorial(63)), Q(-1, factorial(63))))
    for k in reversed(range(31)):
        product = multiply(square, h)
        c = Q((-1)**k, factorial(2*k+1))
        a, b = ints((c, c))
        h = a+product[0], b+product[1]
    sn = multiply(theta, h)
    tail = (Q(2**65, factorial(65))*S).__ceil__()
    lo, hi = sn[0]-tail, sn[1]+tail
    assert lo >= 0
    result = lo*lo//S, ceildiv(hi*hi, S)
    return max(Q(0), Q(result[0], S)), min(Q(1), Q(result[1], S))


@lru_cache(maxsize=32768)
def K(w, d):
    assert 0 <= d < Q(1, 2)
    if d == 0:
        return w-2, w-2
    logarithm = num.logarithm((1+2*d)/(1-2*d))
    return outward((w-logarithm[1]/(2*d), w-logarithm[0]/(2*d)))


@lru_cache(maxsize=32768)
def free(c, w):
    return num.free(c, w)


@lru_cache(maxsize=131072)
def point_D(w, d, v):
    assert w > 2 and 0 <= d < Q(1, 2) and 0 <= v <= 1
    k = K(w, d)
    assert k[0] > 0
    if d == 0 or v == 1:
        return k
    u = d*num.root(v)[0], d*num.root(v)[1]
    lo, hi = k[0], K(w, u[0])[1]
    if 1-v >= Q(1, 2**48):
        fl = free(Q(1, 2)-u[1], w)
        fh = free(Q(1, 2)-u[0], w)
        end = free(Q(1, 2)-d, w)
        denominator = d*d*(1-v)
        lo = max(lo, (fl[0]-end[1])/denominator)
        hi = min(hi, (fh[1]-end[0])/denominator)
    assert 0 < lo <= hi
    return outward((lo, hi))


def D(w, delta, x):
    v = angle(x)
    return point_D(w, delta[1], v[1])[0], point_D(w, delta[0], v[0])[1]


def coefficients(w, delta):
    low, high = delta
    assert 0 <= low <= high < Q(1, 2)
    k = K(w, high)
    assert k[0] > 0
    if high == 0:
        return {'K_min': k, 'a': (Q(0), Q(0)), 'b': (Q(0), Q(0))}
    r = 4*high*high
    H = (w-k[1])/2, (w-k[0])/2
    a = (1/(1-r)-H[1])/2, (1/(1-r)-H[0])/2
    b = (r/(1-r)**2-3*a[1])/3, (r/(1-r)**2-3*a[0])/3
    assert min(a+b) > 0
    return {'K_min': k, 'a': outward(a), 'b': outward(b)}


def local_derivatives(w, delta_hi, v, dlow, constants):
    a, b = constants['a'][1], constants['b'][1]
    if delta_hi == 0 or 1-v < Q(1, 2**24):
        return a, b
    u = num.root(v)
    k_high = K(w, delta_hi*u[0])[1]
    k_low = K(w, delta_hi*u[1])[0]
    local_a = min(a, (k_high-dlow)/(1-v))
    assert local_a >= 0
    r = 4*delta_hi**2
    derivative_upper = -2*r/3 if v == 0 else -(1/(1-r*v)-(w-k_low)/2)/v
    local_b = (2*local_a+derivative_upper)/(1-v)
    assert local_b >= 0
    return outward((Q(0), local_a))[1], outward((Q(0), min(b, local_b)))[1]


def leaf(w, delta, constants, left, right):
    assert 0 <= left < right <= 1
    d = D(w, delta, right)[0]
    rd = num.root(d)[0]
    a, b = local_derivatives(w, delta[1], angle(right)[1], d, constants)
    fv = a/(2*d*rd)
    fvv = 3*a*a/(4*d*d*rd)+b/(2*d*rd)
    M = pi_bounds()[1]**2*(fvv/4+fv/2)
    md = D(w, delta, (left+right)/2)
    fm = 1/num.root(md[1])[1], 1/num.root(md[0])[0]
    h = right-left
    error = h**3*M/24
    return outward((max(Q(0), h*fm[0]-error), h*fm[1]+error))


def scale(w, J):
    low, high = J
    bounds, two = pi_bounds(), num.root(Q(2))
    travel = bounds[0]*low/two[1], bounds[1]*high/two[0]
    return {'J': J, 'travel_integral': travel, 'reflected_cycle_over_epsilon': (2*travel[0], 2*travel[1]), 'epsilon': (1/travel[1], 1/travel[0]),
        'b': (2/high**2, 2/low**2), 'reflection_gate': (w-2)/2}
