"""Certified composition constants and whole-scalar-domain upper certificates."""
from fractions import Fraction as F
from functools import lru_cache
from math import isqrt


def outward(lo,hi,bits=96):
    scale=1<<bits
    return F((lo*scale).__floor__(),scale),F((hi*scale).__ceil__(),scale)


def root(x,bits=96):
    if x<0:raise ValueError('square root domain')
    scale=1<<bits;n=isqrt(x.numerator*scale*scale//x.denominator)
    return F(n,scale),F(n if n*n*x.denominator==x.numerator*scale*scale else n+1,scale)


@lru_cache(None)
def composition(m):
    m=F(m)
    if not 0<m<1:raise ValueError('interior composition')
    a=root(F(2));b=root(F(3,2));v=root(m*(1-m));M=max(m,1-m)
    c=outward(M+(a[0]+b[0])*v[0],M+(a[1]+b[1])*v[1])
    return {'mean':str(m),'mean_offset_abs':abs(1-2*m),'variance_cap':m*(1-m),'amplitude_cap':M,'C_bounds':c}


def scalar(D,d,C):
    D,d,C=map(F,[D,d,C])
    if D<=0 or d<=0 or C<=0:raise ValueError('positive open-target scalar domain')
    L=F(8,3)*d*d;K=F(16,3)*d*C;t0=L/K
    if not 0<t0<1:raise ValueError('split parameter domain')
    A=D-L;sign=K-6*A*t0-3*K*t0*t0
    if sign>=0:
        witness=t0;candidate=D/(1+3*t0*t0);method='AT_SPLIT'
    else:
        r=root(A*A+K*K/3);witness=max(F(0),min(t0,((r[0]+r[1])/2-A)/K))
        candidate=(A+r[1])/2;method='INTERIOR_QUADRATIC'
    value=(A+K*witness)/(1+3*witness*witness)
    lo,hi=outward(value,candidate)
    vertex=min(t0,max(F(0),K/(6*hi)))
    dual=[hi-A,-K,3*hi]
    dual_value=dual[0]+dual[1]*vertex+dual[2]*vertex*vertex
    tail=hi*(1+3*t0*t0)-D
    if not 0<lo<=hi or dual_value<0 or tail<0:raise ValueError('exact scalar dual')
    return {'D_upper':D,'C_upper':C,'L':L,'K':K,'split_t':t0,'A0':A,'derivative_at_split_numerator':sign,
        'method':method,'auxiliary_supremum_bounds':[lo,hi],'scalar_witness_t':witness,'scalar_witness_value':value,
        'dual_quadratic_coefficients':dual,'dual_minimizer_t':vertex,'dual_minimum':dual_value,'tail_guard':tail,
        'composition_field_witness':False}


def view(old,c,tolerance):
    old_interval=list(map(F,old['all_field_critical_b_interval']))
    row={k:old[k] for k in ['view_id','w','mean','all_field_critical_status']}
    row.update(parent_critical_b_interval=old['all_field_critical_b_interval'],new_critical_b_interval=old['all_field_critical_b_interval'],
        parent_sufficient_boundary=old['uniform_global_sufficient_boundary_interval'],action='REUSED_IDENTIFIED_PARENT',
        scalar_certificate=None,strict_upper_gain_lower=None,relative_gain_lower=None,midpoint_stiffness=None,L2_coercivity_lower=None)
    if old['all_field_critical_status']!='ENCLOSED_NOT_EXACT':return row
    Dlo,Dhi=map(F,old['uniform_global_sufficient_boundary_interval'])
    card=scalar(Dhi,F(c['mean_offset_abs']),F(c['C_bounds'][1]));lo,hi=card['auxiliary_supremum_bounds']
    if hi-lo>F(tolerance):raise ValueError('prescribed scalar resolution')
    critical_hi=min(old_interval[1],hi)
    if old_interval[0]>critical_hi:raise ValueError('contradicts accepted critical lower')
    gain=Dlo-hi
    row.update(action='NEW_ALL_FIELD_UPPER',new_critical_b_interval=[old_interval[0],critical_hi],scalar_certificate=card,
        strict_upper_gain_lower=max(F(0),gain),relative_gain_lower=max(F(0),gain)/Dhi)
    if gain>0:
        middle=(Dlo+hi)/2
        row.update(midpoint_stiffness=middle,L2_coercivity_lower=(middle-hi)/2)
    return row
