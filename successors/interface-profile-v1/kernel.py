"""Convex reciprocal brackets and exact implicit-wall scaling."""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt


def out(pair, bits=80):
    a, b = map(Q, pair)
    if a > b:
        raise ValueError('ordered interval')
    n = 2**bits
    return Q((a*n).__floor__(), n), Q((b*n).__ceil__(), n)


def product(a, b):
    values = [x*y for x in a for y in b]
    return min(values), max(values)


@lru_cache(maxsize=32768)
def inverse(pair):
    a, b = pair
    if not 0 < a <= b:
        raise ValueError('strictly positive reciprocal domain')
    return out((1/b, 1/a), 112)


def sqrt_pair(pair):
    a, b = pair
    if not 0 <= a <= b:
        raise ValueError('nonnegative root domain')
    n = 2**112
    lo = isqrt(a.numerator*n*n//a.denominator)
    hi = isqrt(b.numerator*n*n//b.denominator)
    return Q(lo, n), Q(hi+(Q(hi, n)**2 < b), n)


def width(nodes, d, count, q):
    if not 0 < q < Q(1, 2) or len(nodes) != 2*count+1 or count <= 0 or (2*q*count).denominator != 1:
        raise ValueError('positive aligned interior quantile and complete tape')
    start = int(2*q*count)
    lower = upper = Q(0)
    for k in range(start, count):
        mid = inverse(nodes[2*k+1])
        left, right = inverse(nodes[2*k]), inverse(nodes[2*k+2])
        lower += mid[0]
        upper += (left[1]+right[1])/2
    return out((d[0]*lower/count, d[1]*upper/count)), count-start


def curvature(a, w):
    lo, hi = a
    if not 0 < lo <= hi < Q(1, 2) or w <= 2:
        raise ValueError('interior lower binodal and supercritical interaction')
    pair = (1/(hi*(1-hi))-2*w, 1/(lo*(1-lo))-2*w)
    if pair[0] <= 0:
        raise ValueError('strict bulk-well curvature')
    return out(pair)


def concentration(a, q):
    if not 0 <= q <= 1:
        raise ValueError('composition fraction')
    v = [q+(1-2*q)*x for x in a]
    return out((min(v), max(v)))
