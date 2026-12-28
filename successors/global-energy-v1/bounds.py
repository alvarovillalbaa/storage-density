"""Exact elementary bounds and a finite all-field lower relaxation."""
from fractions import Fraction as F
from functools import lru_cache
import hashlib
import struct

INF = 1 << 62


@lru_cache(None)
def log_bounds(x, terms=24):
    x = F(x)
    if x <= 0:
        raise ValueError('log domain')
    k = 0
    while x < 1:
        x *= 2; k -= 1
    while x >= 2:
        x /= 2; k += 1
    def series(y):
        z = (y-1)/(y+1)
        value = 2*sum((z**(2*j+1)/F(2*j+1) for j in range(terms)), F(0))
        tail = 2*z**(2*terms+1)/((2*terms+1)*(1-z*z))
        return value, value+tail
    a, b = series(x); lo, hi = series(F(2))
    return (a+k*lo, b+k*hi) if k >= 0 else (a+k*hi, b+k*lo)


@lru_cache(None)
def pi_bounds(terms=24):
    def atan(x):
        value = sum(((-1)**j*x**(2*j+1)/F(2*j+1) for j in range(terms)), F(0))
        other = value+(-1)**terms*x**(2*terms+1)/F(2*terms+1)
        return min(value, other), max(value, other)
    a, b = atan(F(1, 5)), atan(F(1, 239))
    return 16*a[0]-4*b[1], 16*a[1]-4*b[0]


@lru_cache(None)
def node_costs(w, n, k, scale, terms=24):
    w = F(w); d = max(F(0), 2*w-4); radius = F(1, 2*k); result = []
    for index in range(k):
        c = F(2*index+1, 2*k)
        x, y = log_bounds(2*c, terms), log_bounds(2*(1-c), terms)
        potential_lo = c*x[0]+(1-c)*y[0]-w*(c-F(1, 2))**2
        slope = log_bounds(c/(1-c), terms)
        slope = slope[0]-w*(2*c-1), slope[1]-w*(2*c-1)
        lower = potential_lo-max(map(abs, slope))*radius-d*radius*radius/2
        result.append((scale*lower/n).__floor__())
    return tuple(result)


def coefficients(w, b_lower, n, k, scale):
    if n < 1 or k < 2 or k % 2 or scale < 1 or b_lower <= 0:
        raise ValueError('invalid relaxation grid')
    d = max(F(0), 2*w-4); effective = b_lower-d/F(n*n)
    nodes = list(node_costs(w, n, k, scale))
    coefficient = (scale*effective*n/(2*pi_bounds()[1]**2*k*k)).__floor__() if effective > 0 else None
    return nodes, coefficient


def transform(values, coefficient):
    if coefficient < 0 or not values or min(values) == INF:
        raise ValueError('invalid min convolution')
    if coefficient == 0:
        return [min(values)]*len(values)
    widened = [min(values[max(0, j-1):j+2]) for j in range(len(values))]
    sites, starts = [], []
    for p, cost in enumerate(widened):
        if cost == INF:
            continue
        start = -INF
        while sites:
            q = sites[-1]
            numerator = cost+coefficient*p*p-widened[q]-coefficient*q*q
            denominator = 2*coefficient*(p-q)
            start = -((-numerator)//denominator)
            if start > starts[-1]:
                break
            sites.pop(); starts.pop()
        sites.append(p); starts.append(start if len(sites) > 1 else -INF)
    out, cursor = [], 0
    for j in range(len(values)):
        while cursor+1 < len(sites) and starts[cursor+1] <= j:
            cursor += 1
        p = sites[cursor]; out.append(widened[p]+coefficient*(j-p)**2)
    return out


def digest(rows):
    hasher = hashlib.sha256()
    for row in rows:
        hasher.update(struct.pack('>'+str(len(row))+'q', *row))
    return hasher.hexdigest()


def bellman(nodes, coefficient, n):
    k = len(nodes)
    if n < 1 or k % 2 or coefficient < 0:
        raise ValueError('Bellman domain')
    rows = [[INF]*k for _ in range(k)]
    for j, value in enumerate(nodes):
        rows[j][j] = value
    levels = []
    for blocks in range(1, n+1):
        levels.append({'blocks': blocks, 'resource_rows': len(rows),
            'finite_states': sum(v != INF for row in rows for v in row), 'table_sha256': digest(rows)})
        if blocks == n:
            break
        new = [[INF]*k for _ in range((blocks+1)*(k-1)+1)]
        for total, row in enumerate(rows):
            costs = transform(row, coefficient)
            for j, value in enumerate(costs):
                new[total+j][j] = nodes[j]+value
        rows = new
    low, high = n*k//2-n, n*k//2
    terminals = [(v, s, j) for s in range(max(0, low), min(len(rows)-1, high)+1) for j, v in enumerate(rows[s]) if v != INF]
    best, total, last = min(terminals)
    return {'lower_integer': best, 'terminal_sum_range': [low, high], 'minimizing_terminal': [total, last],
            'terminal_states': len(terminals), 'levels': levels}
