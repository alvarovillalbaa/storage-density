"""Project the inner and outer half-plane intersections onto shared slope."""

from fractions import Fraction as Q
from itertools import combinations

from projection_source import domain, intersect, need, slope_box


def domain_rows(box,ratios):
    lo,hi = box
    a,b = map(Q,ratios)
    return [(('domain',i,0),x,y,rhs,Q(0)) for i,(x,y,rhs) in
            enumerate(((-1,0,-lo),(1,0,hi),(a,-1,0),(-b,1,0)))]


def support(rows,point,sense,rate):
    m,h = point
    tight = [(key,a,b) for key,a,b,c,dt in rows if a*m+b*h==c+rate*dt]
    for key,a,b in tight:
        if b==0 and a*sense>0:
            return [[key,Q(sense,a)]]
    for (key,a,b),(other,d,e) in combinations(tight,2):
        determinant = a*e-b*d
        if determinant:
            u,v = Q(sense*e,determinant),Q(-sense*b,determinant)
            if u>0 and v>0:
                return [[key,u],[other,v]]
    raise ValueError('no normalized supporting rows at directed extreme')


def project(prior,ratios,inner,outer,cap):
    start = domain(prior,ratios)
    proof_rate = cap if cap is not None else Q(0)
    inside,_ = intersect(start,inner[0])
    outside,used = intersect(start,outer[0])
    if cap is not None:
        inside,_ = intersect(inside,inner[1],cap)
        outside,extra = intersect(outside,outer[1],cap)
        used.extend(extra)
    need(inside and outside,'both projected families have a finite witness')
    cert_rows = domain_rows(slope_box(prior),ratios)+used
    result = []
    for sense in (-1,1):
        point = max(inside,key=lambda xy:sense*xy[0])
        edge = max(outside,key=lambda xy:sense*xy[0])
        rate = cap
        if rate is None:
            m,h = point
            rate = max(Q(0),max(((a*m+b*h-c)/dt for _,a,b,c,dt in inner[1]),default=Q(0)))
        result.append({'outer_slope_V_per_sqrt_s':edge[0],'point_V_per_sqrt_s':point,
                       'witness_peak_rate_V_per_s':rate,'support':support(cert_rows,edge,sense,proof_rate)})
    return {'rate_cap_V_per_s':cap,'endpoints':result}


def intervals(card):
    lo,hi = card['endpoints']
    inner = [lo['point_V_per_sqrt_s'][0],hi['point_V_per_sqrt_s'][0]]
    outer = [lo['outer_slope_V_per_sqrt_s'],hi['outer_slope_V_per_sqrt_s']]
    return inner,outer
