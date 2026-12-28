"""Closed cosine-transition energy and continuously optimized width."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
import cosine_records as record

elementary=record.module('_competitor_elementary',record.OWNER/'successors/global-energy-v1/bounds.py')
PAIRS=list(map(Q,['1/1000','1/100','1/20','1/10','1/5','1/3','2/5','9/20']))

def outward(interval,bits=96):
    scale=2**bits;a,b=interval
    return Q((a*scale).__floor__(),scale),Q((b*scale).__ceil__(),scale)

def scaled(k,interval):
    a,b=interval;return (k*a,k*b) if k>=0 else (k*b,k*a)
def add(*items):return tuple(sum(v[k] for v in items) for k in [0,1])
def subtract(a,b):return a[0]-b[1],a[1]-b[0]
def strings(x):return list(map(str,x))

@lru_cache(None)
def potential(w,c):
    w,c=Q(w),Q(c)
    if not 0<c<1:raise ValueError('potential domain')
    h=w*c*(1-c)
    return outward(add(scaled(c,elementary.log_bounds(c)),scaled(1-c,elementary.log_bounds(1-c)),(h,h)))

@lru_cache(None)
def pair_card(w,l):
    w,l=Q(w),Q(l);d=1-2*l;q0,q1=(2*v for v in root(l*(1-l)))
    def entropy(q):
        x,y=elementary.log_bounds((1+q)/4)
        return x+1-q,y+1-q
    e0,e1=entropy(q1)[0],entropy(q0)[1]
    interaction=w*(Q(1,4)-d*d/8);average=outward((e0+interaction,e1+interaction))
    left=potential(w,l);a=outward(subtract(average,left))
    return {'endpoint_potential_interval':strings(left),'ramp_excess_interval':strings(a),'ramp_mean_potential_interval':strings(average)}

@lru_cache(None)
def gradient(b,l):
    g=Q(b)*(1-2*Q(l))**2/16
    return g,g

def root(x,bits=80):
    if x<0:raise ValueError('root domain')
    scale=2**bits;n=isqrt(x.numerator*scale*scale//x.denominator);lo=Q(n,scale)
    return lo,lo if lo*lo==x else Q(n+1,scale)

def width_minimum(a,g,cap):
    if g<=0 or cap<=0:raise ValueError('width domain')
    if a<=0 or g>=a*cap*cap:return 'AT_CAP',None,a*cap+g/cap
    bracket=root(a*g);return 'INTERIOR',strings(bracket),2*bracket[0]

def ramp_trial(case_index,pair_index,w,b,m):
    l=PAIRS[pair_index];h=1-l
    if not l<m<h:return {'case_index':case_index,'pair_index':pair_index,'status':'INELIGIBLE_INVENTORY'}
    d=h-l;p=(m-l)/d;cap=2*min(p,1-p)
    card=pair_card(w,l);a0,a1=map(Q,card['ramp_excess_interval']);f0,f1=map(Q,card['endpoint_potential_interval']);u0,u1=potential(w,m)
    c0,c1=f0-u1,f1-u0;g0,g1=gradient(b,l)
    method,bracket,term=width_minimum(a0,g0,cap)
    tau=min(cap,root(g1/a1)[0]) if a1>0 else cap
    assert 0<tau<=cap
    lower=c0+term;upper=c1+a1*tau+g1/tau;assert lower<=upper and upper-lower<Q(1,10**16)
    status='LOWER_ENERGY' if upper<0 else 'NONLOWER_WITHIN_FAMILY' if lower>=0 else 'NUMERICALLY_UNRESOLVED'
    return {'case_index':case_index,'pair_index':pair_index,'status':status,'width_cap':str(cap),'width':str(tau),
        'minimum_term_method':method,'root_product_interval':bracket,'family_min_energy_interval':strings((lower,upper))}

def negative_mode(w,b,m,max_halvings=64):
    h=1/(m*(1-m))-2*w+b
    if h>=0:return None
    a=min(m,1-m)/2
    for halvings in range(max_halvings+1):
        fourth=2/(m-a)**3+2/(1-m-a)**3;lower=h*a*a/4;upper=lower+fourth*a**4/64
        if upper<0:return {'amplitude':str(a),'halvings':halvings,'fourth_derivative_upper':str(fourth),'energy_change_interval':strings((lower,upper))}
        a/=2
    raise ValueError('negative-mode amplitude budget')

def classify(old,trials,parent):
    eligible=[r for r in trials if r['status']!='INELIGIBLE_INVENTORY'];assert eligible
    best=min(eligible,key=lambda r:(Q(r['family_min_energy_interval'][1]),r['pair_index']))
    interval=[min(Q(r['family_min_energy_interval'][k]) for r in eligible) for k in [0,1]]
    w,b,m=map(Q,[old['w'],old['b'],old['mean']]);h=Q(old['first_hessian']);mode=negative_mode(w,b,m)
    if old['global_status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM':
        status='UNIFORM_UNIQUE_GLOBAL_MINIMUM';assert mode is None and interval[1]>=0
    elif h<0:status='UNIFORM_UNSTABLE_NOT_GLOBAL';assert mode is not None
    elif h>0 and interval[1]<0:status='UNIFORM_STRICT_LOCAL_NOT_GLOBAL'
    elif h>0:status='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED'
    else:status='UNIFORM_MARGINAL_GLOBAL_UNRESOLVED'
    alone=status
    if status=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED' and parent['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL':status=parent['status']
    return {'case_id':old['case_id'],'w':old['w'],'b':old['b'],'mean':old['mean'],'parent_global_status':old['global_status'],
        'parent_linear_status':old['parent_linear_status'],'first_hessian':old['first_hessian'],'status':status,
        'parent_competitor_status':parent['status'],'cosine_alone_status':alone,
        'best_pair_index':best['pair_index'],'best_lower_pair_index':min(eligible,key=lambda r:(Q(r['family_min_energy_interval'][0]),r['pair_index']))['pair_index'],'negative_mode':mode,
        'family_statuses':dict(Counter(r['status'] for r in trials))}
