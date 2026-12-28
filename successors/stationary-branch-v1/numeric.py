"""Directed Decimal intervals for a positive-polynomial period integral."""
from decimal import Context, Decimal as D, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as Q
from math import factorial

DOWN = Context(prec=60, rounding=ROUND_FLOOR)
UP = Context(prec=60, rounding=ROUND_CEILING)


def interval(value):
    value = Q(value)
    return (DOWN.divide(D(value.numerator), D(value.denominator)),
            UP.divide(D(value.numerator), D(value.denominator)))


def add(a, b):
    return DOWN.add(a[0], b[0]), UP.add(a[1], b[1])


def neg(a):
    return a[1].copy_negate(), a[0].copy_negate()


def sub(a, b):
    return add(a, neg(b))


def mul(a, b):
    return (min(DOWN.multiply(x, y) for x in a for y in b),
            max(UP.multiply(x, y) for x in a for y in b))


def div(a, b):
    if b[0] <= 0 <= b[1]:
        raise ValueError('zero interval denominator')
    return mul(a, (DOWN.divide(D(1), b[1]), UP.divide(D(1), b[0])))


def sqrt(a):
    if a[0] < 0:
        raise ValueError('negative interval radicand')
    # Decimal.sqrt is correctly rounded to nearest, regardless of context rounding.
    return (D(0) if a[0] == 0 else DOWN.next_minus(DOWN.sqrt(a[0])),
            D(0) if a[1] == 0 else UP.next_plus(UP.sqrt(a[1])))


def dyadic(a):
    scale = 2**60
    lo, hi = map(Q, a)
    return [Q((lo * scale).__floor__(), scale), Q((hi * scale).__ceil__(), scale)]


def atan_bounds(x, terms=40):
    x = Q(x)
    if not 0 < x < 1 or terms < 1:
        raise ValueError('atan domain')
    partial = sum((-1)**k * x**(2*k+1) / (2*k+1) for k in range(terms))
    nxt = (-1)**terms * x**(2*terms+1) / (2*terms+1)
    return min(partial, partial+nxt), max(partial, partial+nxt)


def pi_bounds():
    a, b = atan_bounds(Q(1, 5)), atan_bounds(Q(1, 239))
    return 16*a[0]-4*b[1], 16*a[1]-4*b[0]


def nodes(count):
    if count < 4 or count % 4:
        raise ValueError('four equal angle segments required')
    pi = pi_bounds()
    p = interval(pi[0])[0], interval(pi[1])[1]
    out = []
    for k in range(count+1):
        if k in (0, count):
            out.append(interval(0 if k == 0 else 1))
            continue
        theta = mul(p, interval(Q(k, 2*count)))
        z = mul(theta, theta)
        h = interval(Q((-1)**29, factorial(59)))
        for j in reversed(range(29)):
            h = add(interval(Q((-1)**j, factorial(2*j+1))), mul(z, h))
        sn = mul(theta, h)
        # Alternating sine tail bounded on 0<=theta<=pi/2<2.
        # Use a symmetric remainder to avoid cancellation assumptions in rounding.
        eps = interval(Q(2**61, factorial(61)))
        sn = add(sn, (eps[1].copy_negate(), eps[1]))
        sq = mul(sn, sn)
        out.append((max(D(0), sq[0]), min(D(1), sq[1])))
    return out


def coefficients(w, delta, terms=128):
    w, delta = Q(w), Q(delta)
    if w < 0 or not 0 < delta < Q(1, 2) or terms < 2:
        raise ValueError('branch domain')
    vals = [Q(0), Q(0)] + [Q(4**n, 2*n*(2*n-1))*delta**(2*n-2) for n in range(2, terms+1)]
    coeff = [sum(vals[max(2, j+1):]) for j in range(terms)]
    ratio = 4*delta*delta
    tail = ratio**(terms+1) / (2*delta*delta*(2*terms+1)*(1-ratio))
    potential = -(w-2)*delta*delta + delta*delta*sum(vals)
    return [interval(c) for c in coeff], interval(tail), interval(potential), interval(delta*delta*tail)


def denominator(w, coeff, tail, v):
    # All coefficients and v are nonnegative: endpoint Horner is monotone.
    lo = hi = D(0)
    for c in reversed(coeff):
        lo = DOWN.add(c[0], DOWN.multiply(v[0], lo))
        hi = UP.add(c[1], UP.multiply(v[1], hi))
    return sub(sub(interval(Q(w)-2), (lo, hi)), (D(0), tail[1]))


def integrals(w, delta, grid, terms=128):
    coeff, tail, potential, potential_tail = coefficients(w, delta, terms)
    endpoint = denominator(w, coeff, tail, interval(1))
    if endpoint[0] <= 0:
        if endpoint[1] >= 0:
            raise ValueError('indeterminate branch boundary')
        return {'endpoint': dyadic(endpoint), 'status': 'NO_SYMMETRIC_MONOTONE_ORBIT'}
    jnodes, knodes = [], []
    for v in grid:
        d = denominator(w, coeff, tail, v)
        root = sqrt(d)
        jnodes.append(div(interval(1), root))
        knodes.append(mul(sub(interval(1), v), root))
    count = len(grid)-1
    def darboux(rows, increasing, end=count):
        left, right = (rows[:end], rows[1:end+1]) if increasing else (rows[1:end+1], rows[:end])
        return (DOWN.divide(sum_down(x[0] for x in left), D(count)),
                UP.divide(sum_up(x[1] for x in right), D(count)))
    j, k = darboux(jnodes, True), darboux(knodes, False)
    b = div(interval(2), mul(j, j))
    gradient = div(mul(interval(Q(delta)**2), k), j)
    energy = add(add(potential, (D(0), potential_tail[1])), mul(interval(2), gradient))
    knots = []
    for index in range(0, count+1, count//4):
        position = interval(Q(1, 2)) if index == 0 else interval(1) if index == count else add(interval(Q(1, 2)), mul(interval(Q(1, 2)), div(darboux(jnodes, True, index), j)))
        composition = add(interval(Q(1, 2)), mul(interval(delta), sqrt(grid[index])))
        if index == 0:
            composition = interval(Q(1, 2))
        knots.append({'angle_fraction': Q(index, count), 's': dyadic(position), 'c': dyadic(composition)})
    return {'status': 'STATIONARY_BRANCH', 'endpoint': dyadic(endpoint), 'J': dyadic(j), 'K': dyadic(k),
            'b': dyadic(b), 'gradient': dyadic(gradient), 'energy_change': dyadic(energy), 'right_half_knots': knots}


def sum_down(values):
    total = D(0)
    for x in values:
        total = DOWN.add(total, x)
    return total


def sum_up(values):
    total = D(0)
    for x in values:
        total = UP.add(total, x)
    return total
