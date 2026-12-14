"""Separate logarithmic-potential finer quadrature, without primary imports.

The generous point pads are consistency-check allowances, not a separately
certified interval implementation of Decimal.ln/trigonometry. The primary
directed entropy-series/Darboux enclosure carries the numerical certificate.
"""
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q


def value(x):
    q = Q(x)
    return D(q.numerator)/D(q.denominator)


def pi_value():
    def arctan(x):
        return sum((-1)**k*x**(2*k+1)/D(2*k+1) for k in range(140))
    return 4*(arctan(D(1)/2)+arctan(D(1)/3))


def sine(theta):
    term = theta
    total = term
    for k in range(1, 45):
        term *= -theta*theta/D(2*k*(2*k+1))
        total += term
    return total


def potential(w, u):
    c = D('0.5')+u
    return c*c.ln()+(1-c)*(1-c).ln()+D(2).ln()-w*u*u


def prepare(count=4096):
    with localcontext() as ctx:
        ctx.prec = 100
        pi = pi_value()
        return [D(0) if k == 0 else D(1) if k == count else sine(pi*D(k)/(2*count)) for k in range(count+1)]


def calculate(w, delta, grid):
    with localcontext() as ctx:
        ctx.prec = 100
        w, delta = value(w), value(delta)
        pad = D('1e-50')
        endpoint = w-((1+2*delta)/(1-2*delta)).ln()/(2*delta)
        if endpoint < -pad:
            return {'status': 'NO_SYMMETRIC_MONOTONE_ORBIT', 'endpoint': endpoint}
        if endpoint <= pad:
            raise ValueError('audit indeterminate endpoint')
        wd = potential(w, delta)
        js, ks = [], []
        for index, z in enumerate(grid):
            d = endpoint if index == len(grid)-1 else (potential(w, delta*z)-wd)/(delta*delta*(1-z*z))
            js.append(1/d.sqrt())
            ks.append((1-z*z)*d.sqrt())
        count = len(grid)-1
        jlo, jhi = sum(js[:-1])/count-pad, sum(js[1:])/count+pad
        klo, khi = sum(ks[1:])/count-pad, sum(ks[:-1])/count+pad
        blo, bhi = 2/jhi**2, 2/jlo**2
        glo, ghi = delta*delta*klo/jhi, delta*delta*khi/jlo
        knots = []
        for k in range(0, count+1, count//4):
            if k in (0, count):
                slo = shi = D('0.5') if k == 0 else D(1)
            else:
                slo = D('0.5')+(sum(js[:k])/count-pad)/(2*jhi)
                shi = D('0.5')+(sum(js[1:k+1])/count+pad)/(2*jlo)
            c = D('0.5')+delta*grid[k]
            knots.append({'s': (slo, shi), 'c': (c-pad, c+pad)})
        return {'status': 'STATIONARY_BRANCH', 'endpoint': endpoint, 'J': (jlo, jhi), 'K': (klo, khi),
                'b': (blo, bhi), 'gradient': (glo, ghi), 'energy_change': (wd+2*glo-pad, wd+2*ghi+pad), 'knots': knots}
