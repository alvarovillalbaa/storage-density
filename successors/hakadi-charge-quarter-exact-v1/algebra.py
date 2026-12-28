"""Small exact systems for matching two four-coordinate quadratic curves."""

from fractions import Fraction as Q
from math import isqrt


def reduced(equations, reverse=False):
    rows = [list(row) for row in equations]
    pivots = []
    for column in range(4):
        order = range(len(pivots),len(rows))
        pick = next((i for i in (reversed(order) if reverse else order) if rows[i][column]),None)
        if pick is None:
            continue
        i = len(pivots)
        rows[i],rows[pick] = rows[pick],rows[i]
        rows[i] = [v/rows[i][column] for v in rows[i]]
        for j,row in enumerate(rows):
            if j!=i and row[column]:
                factor = row[column]
                rows[j] = [a-factor*b for a,b in zip(row,rows[i],strict=True)]
        pivots.append(column)
    if any(row[-1] for row in rows[len(pivots):]):
        return None
    return pivots, rows[:len(pivots)]


def trim(poly):
    while poly and poly[-1]==0:
        poly.pop()
    return poly


def gcd(a,b):
    a,b = trim(list(a)),trim(list(b))
    while b:
        while len(a)>=len(b):
            factor = a[-1]/b[-1]
            i = len(a)-len(b)
            for j,coef in enumerate(b):
                a[i+j] -= factor*coef
            trim(a)
        a,b = b,a
    return [x/a[-1] for x in a] if a else []


def roots(poly):
    if len(poly)<2:
        return []
    if len(poly)==2:
        return [(-poly[0]/poly[1],Q(0),Q(0))]
    constant,linear,quadratic = poly
    disc = linear**2-4*constant*quadratic
    if disc<0:
        return []
    p,q = isqrt(disc.numerator),isqrt(disc.denominator)
    mean = -linear/(2*quadratic)
    if p*p==disc.numerator and q*q==disc.denominator:
        width = Q(p,q)/(2*quadratic)
        return [(t,Q(0),Q(0)) for t in sorted({mean-width,mean+width})]
    return [(mean,s/(2*quadratic),disc) for s in (-1,1)]


def sign(value):
    a,b,d = value
    if b==0 or d==0:
        return (a>0)-(a<0)
    if a==0 or (a>0)==(b>0):
        return (b>0)-(b<0)
    cmp = a*a-b*b*d
    return ((cmp>0)-(cmp<0))*((a>0)-(a<0))


def unit(value):
    a,b,d = value
    return sign(value)>=0 and sign((1-a,-b,d))>=0


def affine(base,multiplier,t):
    a,b,d = t
    return base+multiplier*a,multiplier*b,d


def add(a,b):
    return a[0]+b[0],a[1]+b[1],a[2]


def negate(a):
    return -a[0],-a[1],a[2]


def polynomial(poly,t):
    x,y,d = t
    a,b = Q(0),Q(0)
    for c in reversed(poly):
        a,b = a*x+b*y*d+c,a*y+b*x
    return a,b,d


def solve(first,second,reverse=False):
    equations = [(a[2],a[1],-b[2],-b[1],b[0]-a[0])
                 for a,b in zip(first,second,strict=True)]
    result = reduced(equations,reverse)
    if result is None:
        return "inconsistent",[]
    pivots,rows = result
    if len(pivots)==4:
        u2,u,v2,v = (row[-1] for row in rows)
        candidates = [((u,Q(0),Q(0)),(v,Q(0),Q(0)))] if 0<=u<=1 and 0<=v<=1 and u*u==u2 and v*v==v2 else []
        return "rank_four",candidates
    if len(pivots)<3:
        return "low_rank",[]
    free, = set(range(4))-set(pivots)
    point = [(Q(0),Q(1))]*4
    for p,row in zip(pivots,rows,strict=True):
        point[p] = row[-1],-row[free]
    polys = []
    for i,j in ((0,1),(2,3)):
        base,slope = point[j]
        polys.append([base*base-point[i][0],2*base*slope-point[i][1],slope*slope])
    common = gcd(*polys)
    if not common:
        return "low_rank",[]
    candidates = []
    for root in roots(common):
        u,v = (affine(*point[j],root) for j in (1,3))
        if unit(root) and unit(u) and unit(v):
            candidates.append((u,v))
    return "rank_three",candidates


def slices(first,second):
    for left,right,swap in ((first,second,False),(second,first,True)):
        for at in (Q(0),Q(1,2),Q(1)):
            compatible = None
            for a,b in zip(left,right,strict=True):
                want = polynomial(a,(at,Q(0),Q(0)))[0]
                equation = trim([b[0]-want,b[1],b[2]])
                if equation:
                    compatible = equation if compatible is None else gcd(compatible,equation)
            possibilities = [(p,Q(0),Q(0)) for p in (Q(0),Q(1,2),Q(1))] if compatible is None else roots(compatible)
            for point in possibilities:
                if unit(point):
                    pair = ((at,Q(0),point[2]),point)
                    yield pair[::-1] if swap else pair
