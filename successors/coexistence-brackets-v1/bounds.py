"""Rational enclosures of finite witnesses and an all-field upper certificate."""
from fractions import Fraction as Q
from functools import lru_cache

import record

elementary = record.module('_coexistence_primary_elementary', record.HERE.parent/'global-energy-v1/bounds.py')


def outward(interval, places):
    scale = 10**places
    a,b = interval
    return Q((a*scale).__floor__(),scale), Q((b*scale).__ceil__(),scale)


def scale(k, interval):
    a,b = interval
    return (k*a,k*b) if k >= 0 else (k*b,k*a)


def add(*terms):
    return sum(t[0] for t in terms), sum(t[1] for t in terms)


@lru_cache(None)
def log_interval(c):
    return outward(elementary.log_bounds(c),32)


def log_term(c, coefficient):
    return scale(coefficient,log_interval(c)) if c else (Q(0),Q(0))


def potential(w, c):
    exact = w*c*(1-c)
    return add(log_term(c,c),log_term(1-c,1-c),(exact,exact))


def primitive(w, c):
    exact = (1-2*c)/4+w*c*c*(3-2*c)/6
    return add(log_term(c,c*c/2),log_term(1-c,-(1-c)**2/2),(exact,exact))


def profile(w, m, knots, budget):
    points = [tuple(map(Q,r)) for r in knots]
    record.need(2 <= len(points) <= budget and points[0][0] == 0 and points[-1][0] == 1 and
                all(0 <= c <= 1 for _,c in points), 'profile domain')
    mass = derivative = Q(0)
    terms = []
    for (left,a),(right,b) in zip(points,points[1:]):
        width = right-left
        record.need(width > 0, 'ordered knots')
        mass += width*(a+b)/2
        derivative += (b-a)**2/width
        bulk = potential(w,a) if a == b else scale(1/(b-a),add(primitive(w,b),scale(-1,primitive(w,a))))
        terms.append(scale(width,bulk))
    record.need(mass == m and derivative > 0, 'exact mass and nonconstant profile')
    return add(*terms,scale(-1,potential(w,m))), derivative


def positive_form(w, kappa, m, b):
    deficit = 2*w-kappa[0]-b
    curvature_gap = 1/(m*(1-m))-kappa[1]
    s = max(deficit,Q(0))
    a,c = curvature_gap-2*s, 3*(b-s)
    return a, c, a*c-4*s*s


def upper(w, m, places):
    record.need(0 < m < Q(1,2),'canonical lower mean')
    kappa = scale(2/(1-2*m),log_interval((1-m)/m))
    source = 2*w-kappa[0]
    record.need(source > 0 and all(v > 0 for v in positive_form(w,kappa,m,source)), 'positive entropy boundary')
    lower,high = Q(0),source
    for _ in range(52):
        mid = (lower+high)/2
        if all(v > 0 for v in positive_form(w,kappa,m,mid)):
            high = mid
        else:
            lower = mid
    b = outward((high,high),places)[1]
    return b, kappa, positive_form(w,kappa,m,b)


def witness(w, m, knots, p):
    difference, derivative = profile(w,m,knots,p['profile_budget'])
    record.need(difference[1] < 0, 'strict negative bulk excess')
    a,b = outward(elementary.pi_bounds(),32)
    threshold = -2*a*a*difference[1]/derivative, -2*b*b*difference[0]/derivative
    threshold = outward(threshold,p['witness_interval_decimal_places'])
    factor = 10**p['upper_decimal_places']
    lower = Q((threshold[0]*factor).__ceil__()-1,factor)
    record.need(0 < lower < threshold[0], 'positive strict witness stiffness')
    rounding = p['witness_interval_decimal_places']
    return {'bulk_excess_interval':outward(difference,rounding),'derivative_integral':derivative,
            'profile_zero_stiffness_interval':threshold,'lower':lower}
