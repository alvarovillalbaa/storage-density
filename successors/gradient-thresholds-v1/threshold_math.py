"""Critical gradient threshold from exact quadratic maxima and actual width witnesses."""
from fractions import Fraction as Q
from functools import lru_cache
import threshold_records as record

record.module('endpoint_records',record.PARENT/'endpoint_records.py')
shape=record.module('_threshold_shape',record.PARENT/'endpoint_math.py')

def maximum(C,A,cap):
    candidates=[(Q(0),None,'ZERO'),(-C*cap-A*cap*cap,cap,'AT_CAP')]
    if A>0:
        x=-C/(2*A)
        if 0<x<cap:candidates.append((-C*x-A*x*x,x,'INTERIOR_VERTEX'))
    return max(candidates,key=lambda x:x[0])

def threshold(C,A,g,cap):
    c0,c1=C;a0,a1=A;g0,g1=g;assert g0>0 and cap>0
    qlo,tau,method=maximum(c1,a1,cap);qup,_,_=maximum(c0,a0,cap)
    lo=Q(0) if qlo==0 else max(Q(0),shape.rounded((qlo/g1,qlo/g1))[0])
    hi=Q(0) if qup==0 else shape.rounded((qup/g0,qup/g0))[1]
    assert 0<=lo<=hi
    return {'critical_b_interval':list(map(str,(lo,hi))),'witness_width':None if tau is None else str(tau),'witness_method':method,
        'threshold_status':'NO_POSITIVE_THRESHOLD' if hi==0 else 'POSITIVE_THRESHOLD' if lo>0 else 'SIGN_UNRESOLVED'}

@lru_cache(None)
def kappa(m):
    if m==Q(1,2):return Q(4),Q(4)
    return shape.rounded(shape.scaled(2/(1-2*m),shape.elementary.log_bounds((1-m)/m)))

def profile(vi,pi,w,m,pair,tolerance):
    l,h=Q(pair['l']),Q(pair['h'])
    if not l<m<h:return {'view_index':vi,'pair_index':pi,'status':'INELIGIBLE_INVENTORY'}
    p=(m-l)/(h-l);cap=2*min(p,1-p)
    C=shape.sub(shape.add(shape.scaled(1-p,shape.potential(w,l)),shape.scaled(p,shape.potential(w,h))),shape.potential(w,m))
    A=tuple(map(Q,shape.pair_card(w,l,h)['ramp_excess_interval']));g=shape.gradient(Q(1),l,h)
    card=threshold(C,A,g,cap);lo,hi=map(Q,card['critical_b_interval']);assert hi-lo<tolerance
    return {'view_index':vi,'pair_index':pi,'status':'ELIGIBLE','width_cap':str(cap),**card}

def summarize(view,selected,pairs):
    w,m=Q(view['w']),Q(view['mean']);good=[r for r in selected if r['status']=='ELIGIBLE'];assert good
    lower=max(Q(r['critical_b_interval'][0]) for r in good);upper=max(Q(r['critical_b_interval'][1]) for r in good)
    best=max(good,key=lambda r:(Q(r['critical_b_interval'][0]),-r['pair_index'])) if lower>0 else None
    linear=2*w-1/(m*(1-m));k0,k1=kappa(m);sufficient=(2*w-k1,2*w-k0)
    global_lo=max(Q(0),linear,lower);global_hi=max(Q(0),sufficient[1]);assert global_lo<=global_hi
    floor=max(Q(0),linear)
    band='BAND_CERTIFIED' if lower>floor else 'NO_BAND_IN_CATALOG' if upper<=floor else 'BAND_BOUNDARY_UNRESOLVED'
    exact='EXACT_ZERO' if global_hi==0 else 'EXACT_POSITIVE' if global_lo==global_hi else 'ENCLOSED_NOT_EXACT'
    return {**view,'linear_instability_boundary':str(linear),'kappa_interval':list(map(str,(k0,k1))),
        'uniform_global_sufficient_boundary_interval':list(map(str,sufficient)),
        'catalog_critical_b_interval':list(map(str,(lower,upper))),'critical_pair_index':None if best is None else best['pair_index'],
        'witness_width':None if best is None else best['witness_width'],'local_stability_b_floor':str(floor),
        'metastable_band_status':band,'metastable_open_band':list(map(str,(floor,lower))) if band=='BAND_CERTIFIED' else None,
        'all_field_critical_b_interval':list(map(str,(global_lo,global_hi))),'all_field_critical_status':exact}

def classify(old,view):
    b=Q(old['b']);linear=Q(view['linear_instability_boundary']);upper=Q(view['all_field_critical_b_interval'][1]);trial=Q(view['catalog_critical_b_interval'][0])
    if b>=upper:status='UNIFORM_UNIQUE_GLOBAL_MINIMUM'
    elif b<linear:status='UNIFORM_UNSTABLE_NOT_GLOBAL'
    elif b<trial:
        assert b>linear;status='UNIFORM_STRICT_LOCAL_NOT_GLOBAL'
    elif b>linear:status='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED'
    else:status='UNIFORM_MARGINAL_GLOBAL_UNRESOLVED'
    assert status==old['status']
    return {k:old[k] for k in ['case_id','w','b','mean','first_hessian','status']}
