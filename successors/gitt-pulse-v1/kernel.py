"""Certify root-time fits over a continuous interval of allowed onsets."""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt

import record

affine = record.module('_gitt_pulse_affine',record.KERNEL)


@lru_cache(maxsize=32768)
def root(x,bits):
    numerator = isqrt((x.numerator << (2*bits))//x.denominator)
    denominator = 1<<bits
    low = Q(numerator,denominator)
    return low,low if low*low==x else Q(numerator+1,denominator)


def rounded_down(x):
    return Q((x*10**12).__floor__(),10**12)


def signed_sag(points,sign,delta,bits,square):
    (_,a,x),(_,b,y),(_,c,z) = points
    if square:
        u,v,w = (root(t+delta,bits) for t in (a,b,c))
        ratio_low = (v[0]-u[1])/(w[1]-u[0])
        ratio_high = (v[1]-u[0])/(w[0]-u[1])
    else:
        ratio_low = ratio_high = (b-a)/(c-a)
    candidates = [sign*(y-x)+(sign*(x-z))*t for t in (ratio_low,ratio_high)]
    return min(candidates)/2


def certificate(points,delta,bits,square):
    x = [root(t+delta,bits) if square else (t,t) for _,t,_ in points]
    trial = affine.fit([(pair[0],v,i) for (i,_,v),pair in zip(points,x,strict=True)])
    a,b = trial['offset_V'],trial['slope_V_per_V']
    bounds = [(max(abs(v-a-b*x0),abs(v-a-b*x1)),i) for (i,_,v),(x0,x1) in zip(points,x,strict=True)]
    upper,worst = max(bounds,key=lambda v:(v[0],-v[1]))
    support = trial['dual']
    if upper == 0 or not support:
        lower = Q(0)
        triple = None
    else:
        record.need(len(support)==3,'non-collinear affine dual needs three distinct rows')
        indices = [v['source_row'] for v in support]
        sign = 1 if support[1]['weight']>0 else -1
        chosen = [p for p in points if p[0] in indices]
        record.need([p[0] for p in chosen]==indices,'ordered pulse triple')
        triple = [*indices,sign]
        lower = max(0,signed_sag(chosen,sign,delta,bits,square))
    if not square:
        record.need(lower==upper,'exact affine time bound')
    return {'delta_s':delta,'offset_V':a,'slope':b,'error_interval_V':[lower,upper],
            'worst_source_row':worst,'triple':triple}


def cell(indexed,triple,a,b,bits):
    if triple is None:
        return Q(0)
    i,j,k,sign = triple
    points = [indexed[idx] for idx in (i,j,k)]
    direction = sign*(points[0][2]-points[-1][2])
    end = b if direction>0 else a
    return max(0,rounded_down(signed_sag(points,sign,end,bits,True)))


def unknown_onset(points,limit,fixed,p):
    need = record.need
    bits,tolerance = p['root_grid_bits'],Q(p['maximum_optimum_width_V'])
    indexed = {row[0]:row for row in points}
    lo,hi = Q(0),limit
    other = certificate(points,hi,bits,True)
    best = min((fixed,other),key=lambda v:v['error_interval_V'][1])
    tested = {tuple(r) for r in (fixed['triple'],other['triple']) if r is not None}
    cover = []
    for _ in range(p['maximum_phase_splits']+1):
        floor,triple = max(((cell(indexed,r,lo,hi,bits),r) for r in tested),default=(Q(0),None))
        lower = min([floor,*(v[3] for v in cover)])
        upper = best['error_interval_V'][1]
        if upper-lower<=tolerance:
            need(0<=lower<=upper,'valid onset optimum interval')
            cover.append([lo,hi,triple,floor])
            return {'status':'ENCLOSED','domain_s':[Q(0),limit],'error_interval_V':[lower,upper],
                    'attaining_upper':best,'cover':sorted(cover,key=lambda v:v[0])}
        mid = (lo+hi)/2
        sample = certificate(points,mid,bits,True)
        if sample['error_interval_V'][1]<upper:
            best = sample
        r = sample['triple']
        if r is None:
            need(best['error_interval_V'][1]<=tolerance,'zero-support upper strip meets tolerance')
            cover.append([lo,hi,None,Q(0)])
            return {'status':'ENCLOSED','domain_s':[Q(0),limit],'error_interval_V':[Q(0),best['error_interval_V'][1]],
                    'attaining_upper':best,'cover':sorted(cover,key=lambda v:v[0])}
        tested.add(tuple(r))
        i,_,j,sign = r
        if sign*(indexed[i][2]-indexed[j][2])>0:
            cover.append([lo,mid,r,cell(indexed,r,lo,mid,bits)])
            lo = mid
        else:
            cover.append([mid,hi,r,cell(indexed,r,mid,hi,bits)])
            hi = mid
    raise ValueError('complete onset enclosure failed the registered tolerance')
