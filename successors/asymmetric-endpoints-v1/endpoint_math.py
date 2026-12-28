"""Asymmetric plateau/linear-ramp energies and complete continuous-width supports."""
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
import endpoint_records as record

elementary=record.module('_endpoint_elementary',record.OWNER/'successors/global-energy-v1/bounds.py')

def rounded(pair,bits=96):
    scale=2**bits;a,b=pair
    return Q((a*scale).__floor__()-1,scale),Q((b*scale).__ceil__()+1,scale)
def scaled(k,p):return (k*p[0],k*p[1]) if k>=0 else (k*p[1],k*p[0])
def add(*items):return tuple(sum(v[k] for v in items) for k in [0,1])
def sub(a,b):return a[0]-b[1],a[1]-b[0]
def strings(pair):return list(map(str,pair))

@lru_cache(None)
def potential(w,c):
    assert 0<c<1
    value=w*c*(1-c)
    return rounded(add(scaled(c,elementary.log_bounds(c)),scaled(1-c,elementary.log_bounds(1-c)),(value,value)))

@lru_cache(None)
def primitive(w,c):
    value=-c*c/4+(1-c)**2/4+w*(c*c/2-c**3/3)
    return rounded(add(scaled(c*c/2,elementary.log_bounds(c)),scaled(-(1-c)**2/2,elementary.log_bounds(1-c)),(value,value)))

@lru_cache(None)
def pair_card(w,l,h):
    assert 0<l<h<1
    average=rounded(scaled(1/(h-l),sub(primitive(w,h),primitive(w,l))))
    excess=rounded(sub(average,scaled(Q(1,2),add(potential(w,l),potential(w,h)))))
    return {'ramp_mean_potential_interval':strings(average),'ramp_excess_interval':strings(excess)}

@lru_cache(None)
def gradient(b,l,h):
    lo,hi=elementary.pi_bounds();factor=b*(h-l)**2/2
    return rounded((factor/(hi*hi),factor/(lo*lo)))

def root(q,bits=80):
    if q<0:raise ValueError('root domain')
    scale=2**bits;n=isqrt(q.numerator*scale*scale//q.denominator);lo=Q(n,scale)
    return lo,lo if lo*lo==q else Q(n+1,scale)

def trial(ci,pi,w,b,m,pair):
    l,h=Q(pair['l']),Q(pair['h'])
    if not l<m<h:return {'case_index':ci,'pair_index':pi,'status':'INELIGIBLE_INVENTORY'}
    p=(m-l)/(h-l);cap=2*min(p,1-p)
    card=pair_card(w,l,h);a0,a1=map(Q,card['ramp_excess_interval'])
    c0,c1=sub(add(scaled(1-p,potential(w,l)),scaled(p,potential(w,h))),potential(w,m));g0,g1=gradient(b,l,h)
    assert g0>0 and cap>0
    if a0<=0 or g0>=a0*cap*cap:method='AT_CAP';bracket=None;term=a0*cap+g0/cap
    else:method='INTERIOR';r=root(a0*g0);bracket=strings(r);term=2*r[0]
    tau=min(cap,root(g1/a1)[0]) if a1>0 else cap;assert 0<tau<=cap
    lower=c0+term;upper=c1+a1*tau+g1/tau;assert 0<=upper-lower<Q(1,10**16)
    return {'case_index':ci,'pair_index':pi,'status':'LOWER_ENERGY' if upper<0 else 'NONLOWER_WITHIN_FAMILY' if lower>=0 else 'NUMERICALLY_UNRESOLVED',
        'width_cap':str(cap),'width':str(tau),'minimum_term_method':method,'root_product_interval':bracket,'family_min_energy_interval':strings((lower,upper))}

def interval(rows):
    good=[r for r in rows if r['status']!='INELIGIBLE_INVENTORY'];assert good
    return [min(Q(r['family_min_energy_interval'][i]) for r in good) for i in [0,1]]

def classify(old,selected,pairs,offset):
    base={k:old[k] for k in ['case_id','w','b','mean','first_hessian']}
    base.update(parent_status=old['status'],status=old['status'],searched=selected is not None,trial_offset=offset,
        best_pair_index=None,family_min_energy_interval=None,symmetric_min_energy_interval=None,asymmetric_min_energy_interval=None,new_exclusion_reason='NONE')
    if selected is None:return base
    assert old['status']=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED' and Q(old['first_hessian'])>0
    all_min=interval(selected);sym=interval([r for r in selected if pairs[r['pair_index']]['symmetric']]);asym=interval([r for r in selected if not pairs[r['pair_index']]['symmetric']])
    eligible=[r for r in selected if r['status']!='INELIGIBLE_INVENTORY'];best=min(eligible,key=lambda r:(Q(r['family_min_energy_interval'][1]),r['pair_index']))
    reason='NONE'
    if all_min[1]<0:
        base['status']='UNIFORM_STRICT_LOCAL_NOT_GLOBAL'
        reason='SYMMETRIC_GRID_WITNESS' if sym[1]<0 else 'ASYMMETRIC_WITNESS_SYMMETRIC_GRID_NONLOWER' if sym[0]>=0 else 'ASYMMETRIC_WITNESS_SYMMETRIC_UNRESOLVED'
    base.update(best_pair_index=best['pair_index'],family_min_energy_interval=strings(all_min),symmetric_min_energy_interval=strings(sym),
        asymmetric_min_energy_interval=strings(asym),new_exclusion_reason=reason)
    return base
