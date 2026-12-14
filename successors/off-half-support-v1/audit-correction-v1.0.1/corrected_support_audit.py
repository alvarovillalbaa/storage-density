"""Versioned reciprocal-first power-of-four certificate audit."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys
import support_records as record
import support_inputs as source

def independent_process():
    forbidden={record.HERE/'support_math.py',record.HERE/'study.py'}
    for module in list(sys.modules.values()):
        path=getattr(module,'__file__',None)
        if path and Path(path).resolve() in forbidden:raise AssertionError('audit imported primary')

@lru_cache(None)
def log_interval(value):
    x=Q(value)
    if x<=0:raise ValueError('audit logarithm domain')
    if x<1:
        a,b=log_interval(1/x);return -b,-a
    exponent=0
    while x<1:x*=4;exponent-=1
    while x>=4:x/=4;exponent+=1
    def integral_series(y):
        z=(y-1)/(y+1);power=z;answer=Q(0);square=z*z
        for n in range(96):answer+=power/(2*n+1);power*=square
        return 2*answer,2*answer+2*power/(193*(1-square))
    left,right=integral_series(x);a,b=integral_series(Q(4))
    return (left+exponent*a,right+exponent*b) if exponent>=0 else (left+exponent*b,right+exponent*a)

@lru_cache(None)
def curvature(mean):
    m=Q(mean)
    if not 0<m<1:raise ValueError('audit mean domain')
    if m==Q(1,2):return Q(4),Q(4)
    # Work on the full signed ratio rather than reflecting before the logarithm.
    a,b=log_interval((1-m)/m);factor=Q(2)/(1-2*m)
    return (factor*a,factor*b) if factor>0 else (factor*b,factor*a)

def verify(report,p,pin,counts):
    independent_process();cards,parent=source.inputs();means=cards['mean_compositions']
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json')
    assert report['new_measurements']==report['new_source_states']==0
    for key in ['physical_validation','full_miscibility_map_solved','stationary_fundamental_global_minima_reclassified']:assert report[key] is False
    assert report['operating_authority']=='none'
    assert len(report['coefficients'])==21 and len(report['profiles'])==70 and len(report['rows'])==1470 and len(report['probes'])==483
    intervals={}
    for m,row in zip(means,report['coefficients'],strict=True):
        assert set(row)=={'mean','curvature_interval'} and row['mean']==m
        lo,hi=map(Q,row['curvature_interval']);a,b=curvature(Q(m));assert 4<=lo<=a<=b<=hi and hi-lo<Q(1,10**24)
        if Q(m)!=Q(1,2):assert b<1/(Q(m)*(1-Q(m))) and lo>4
        intervals[Q(m)]=(lo,hi);counts['mean_coefficient_enclosures']+=1
    for m in means:
        assert intervals[Q(m)]==intervals[1-Q(m)];counts['reflected_coefficient_equalities']+=1
    for old,row in zip(parent['profiles'],report['profiles'],strict=True):
        v=2*Q(old['w'])-Q(old['b']);assert row['profile_id']==old['profile_id'] and row['w']==old['w'] and row['b']==old['b'] and row['v']==str(v)
        assert row['parent_finite_spinodal']==old['finite_spinodal']
        if v<=4:
            assert row=={'profile_id':old['profile_id'],'w':old['w'],'b':old['b'],'v':str(v),'parent_finite_spinodal':old['finite_spinodal'],
                'status':'ALL_MEANS_CERTIFIED','lower_boundary_interval':None,'upper_boundary_interval':None}
        else:
            lo,hi=map(Q,row['lower_boundary_interval']);assert 0<lo<hi<Q(1,2) and hi-lo==Q(1,2**(p['boundary_bisections']+1))
            assert curvature(lo)[0]>=v and curvature(hi)[1]<=v
            assert row=={'profile_id':old['profile_id'],'w':old['w'],'b':old['b'],'v':str(v),'parent_finite_spinodal':old['finite_spinodal'],
                'status':'SUFFICIENT_OUTER_MEAN_REGIONS','lower_boundary_interval':[str(lo),str(hi)],'upper_boundary_interval':[str(1-hi),str(1-lo)]}
            # The sufficient-global outer boundary precedes the local-spinodal one.
            assert 1/(hi*(1-hi))>v;counts['boundary_sign_certificates']+=2;counts['global_before_local_boundary_checks']+=1
        counts['profile_rows']+=1
    for old,row in zip(parent['cases'],report['rows'],strict=True):
        m,w,b=map(Q,[old['x'],old['w'],old['b']]);lo,hi=intervals[m];a,z=b+lo-2*w,b+hi-2*w
        status='UNIFORM_UNIQUE_GLOBAL_MINIMUM' if a>=0 else 'NOT_DETERMINED'
        assert row=={'case_id':old['case_id'],'profile_id':old['profile_id'],'w':str(w),'b':str(b),'mean':str(m),
            'parent_global_status':old['global_status'],'parent_linear_status':old['linear_status'],'first_hessian':old['first_hessian'],
            'support_margin_interval':[str(a),str(z)],'global_status':status,
            'new_uniform_minimum_certificate':status=='UNIFORM_UNIQUE_GLOBAL_MINIMUM' and old['global_status']=='NOT_DETERMINED',
            'negative_margin_is_not_nonuniform_minimum':True}
        assert old['global_status']!='UNIFORM_UNIQUE_GLOBAL_MINIMUM' or status==old['global_status']
        assert status!='UNIFORM_UNIQUE_GLOBAL_MINIMUM' or Q(old['first_hessian'])>=0
        counts['state_rows']+=1
    expected_pairs=[(Q(m),c) for m in means for c in [Q(0),*map(Q,means),Q(1)]]
    for row,(m,c) in zip(report['probes'],expected_pairs,strict=True):
        assert set(row)=={'mean','target','gap_interval','status'} and (Q(row['mean']),Q(row['target']))==(m,c)
        left=right=Q(0)
        for x,y in [(c,m),(1-c,1-m)]:
            if x:
                a,b=log_interval(x/y);left+=x*a;right+=x*b
        a,b=curvature(m);square=(c-m)**2;low,high=left-b*square/2,right-a*square/2
        lo,hi=map(Q,row['gap_interval']);assert lo<=low<=high<=hi
        equal=c==m or m!=Q(1,2) and c==1-m
        assert row['status']==('EQUALITY_BY_IDENTITY' if equal else 'STRICT_POSITIVE_PROBE')
        assert lo<=0<=hi if equal else lo>0
        counts['pointwise_probes']+=1
    rows=report['rows'];profiles=report['profiles'];probes=report['probes']
    expected_counts={'profiles':70,'states':1470,'mean_coefficients':21,'pointwise_probes':483,
        'global_statuses':dict(Counter(r['global_status'] for r in rows)),
        'parent_global_certificates':1008,'new_global_certificates':sum(r['new_uniform_minimum_certificate'] for r in rows),
        'boundary_statuses':dict(Counter(r['status'] for r in profiles)),
        'probe_statuses':dict(Counter(r['status'] for r in probes)),
        'unchanged_parent_linear_statuses':dict(Counter(r['parent_linear_status'] for r in rows))}
    assert report['counts']==expected_counts
    assert set(report)=={'status','version','freeze_sha256','source_binding_sha256','coefficients','profiles','rows','probes','counts',
        'new_measurements','new_source_states','physical_validation','full_miscibility_map_solved','stationary_fundamental_global_minima_reclassified','operating_authority'}
    independent_process();return expected_counts
