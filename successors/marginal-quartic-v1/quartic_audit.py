"""Separate polynomial moments,Taylor6 remainder and polynomial root signs."""
from collections import Counter
from fractions import Fraction as Q
from math import comb,factorial
from pathlib import Path
import sys
import quartic_records as record

def independent_process():
    forbidden={record.HERE/'quartic_model.py',record.HERE/'study.py'}
    assert all(not getattr(m,'__file__',None) or Path(m.__file__).resolve() not in forbidden for m in list(sys.modules.values())),'primary imported'

def moment(a,t,n):
    # cos(2theta)=2*cos(theta)^2-1;integrate powers of cos(theta) directly.
    field=[-t,a,2*t];power=[Q(1)]
    for _ in range(n):
        new=[Q(0)]*(len(power)+2)
        for i,x in enumerate(power):
            for j,y in enumerate(field):new[i+j]+=x*y
        power=new
    return sum(v*Q(comb(i,i//2),2**i) for i,v in enumerate(power) if i%2==0)

def energy(m,w,b,a,t):
    rho=abs(a)+abs(t);assert 0<rho<min(m,1-m)
    poly=b*(a*a/4+t*t)
    for n in range(2,7):
        coefficient=((-1)**n/m**(n-1)+1/(1-m)**(n-1))/Q(n*(n-1))
        if n==2:coefficient-=w
        poly+=coefficient*moment(a,t,n)
    remainder=(1/(m-rho)**6+1/(1-m-rho)**6)*rho**7/42
    return poly-remainder,poly+remainder

def trial_check(trial,m,w,b,d,cap):
    a,t=Q(trial['amplitude']),Q(trial['second_harmonic_amplitude']);k=trial['dyadic_step'];assert 2<=k<=cap and a==min(m,1-m)/2**k and t==d*a*a
    rho=abs(a)+abs(t);assert Q(trial['rho_bound'])==rho<min(m,1-m)/2
    K=a*a/4+t*t;assert Q(trial['gradient_factor'])==K>0
    lo,hi=map(Q,trial['energy_interval']);audit_lo,audit_hi=energy(m,w,b,a,t);assert lo<=audit_lo<=audit_hi<=hi<0
    polynomial=Q(trial['Taylor4']);remainder=Q(trial['remainder5']);assert [polynomial-remainder,polynomial+remainder]==[lo,hi] and remainder>0
    bands=list(map(Q,trial['strict_local_non_global_open_band']));assert bands[0]==b and bands[1]==b-hi/(2*K)>b and Q(trial['energy_upper_at_band_top'])==hi/2<0

def root_check(locus,w,bits):
    assert Q(locus['w'])==w
    if w<=2:assert locus=={'w':str(w),'status':'NO_POSITIVE_MARGINAL_DOMAIN'};return
    assert locus['status']=='CONTINUOUS_LOCUS_ENCLOSED'
    q0,q1=map(Q,locus['q_interval']);poly=lambda x:36*w*x*x-(12*w+22)*x+7
    assert 1/(2*w)<q0<=q1<Q(1,4) and poly(q0)>=0>=poly(q1) and q1-q0<Q(1,2**(bits-4))
    l,r=map(Q,locus['lower_mean_zero_quartic_interval']);s,t=map(Q,locus['lower_mean_positive_b_boundary_interval'])
    assert 0<s<=t<l<=r<Q(1,2) and l*(1-l)<=q0<=q1<=r*(1-r) and r-l<Q(1,2**(bits-4))
    assert s*(1-s)<=1/(2*w)<=t*(1-t) and list(map(Q,locus['upper_mean_zero_quartic_interval']))==[1-r,1-l]
    assert locus['negative_quartic_open_mean_bands']==2 and locus['positive_quartic_open_mean_band']==1 and locus['zero_quartic_nonlinear_classification']=='UNRESOLVED'

def verify(report,p,pin):
    independent_process();parent=record.cohort();assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['limits']==p['limits'] and report['units']=={'mean':'1','w':'1','b':'1','free_energy':'1','amplitude':'1'}
    assert report['new_measurements']==0 and report['operating_authority']=='none' and report['source_rows']==parent['source_rows'] and len(report['rows'])==len(parent['views'])==147
    counts=Counter()
    for row,old in zip(report['rows'],parent['views'],strict=True):
        assert row['parent_view']==old and all(row[k]==old[k] for k in ['view_id','w','mean']) and row['global_minimum_status']=='NOT_DETERMINED'
        m,w=Q(old['mean']),Q(old['w']);b=2*w-1/(m*(1-m));assert Q(row['marginal_b'])==b
        counts['source_views_rejoined']+=1
        if b<=0:
            assert row['normal_form'] is row['finite_trial'] is None and row['status']=='NO_POSITIVE_MARGINAL_STIFFNESS';continue
        third=(2*m-1)/(m*m*(1-m)**2);fourth=2*(1-3*m+3*m*m)/(m**3*(1-m)**3);d=-third/(12*b);q=fourth/64-third*third/(192*b)
        form=row['normal_form'];assert list(map(Q,[form[k] for k in ['third_derivative','fourth_derivative','second_harmonic_coefficient','reduced_quartic','complement_coercivity_normalized']]))==[third,fourth,d,q,3*b/8]
        assert list(map(Q,form['quartic_terms']))==[fourth/64,third*d/8,3*b*d*d/4] and sum(map(Q,form['quartic_terms']))==q
        assert (q>0)-(q<0)==((36*w*(m*(1-m))**2-(12*w+22)*m*(1-m)+7)<0)-((36*w*(m*(1-m))**2-(12*w+22)*m*(1-m)+7)>0)
        counts['whole_complement_normal_forms']+=1
        if q<0:
            assert row['status']=='MARGINAL_NOT_LOCAL_MINIMUM';trial_check(row['finite_trial'],m,w,b,d,p['amplitude_step_cap']);counts['finite_negative_witnesses']+=1;counts['Taylor6_energy_intervals']+=1
        else:assert row['finite_trial'] is None and row['status']==('MARGINAL_STRICT_LOCAL_MINIMUM' if q>0 else 'ZERO_QUARTIC_UNRESOLVED')
    ws=list(dict.fromkeys(v['w'] for v in parent['views']));assert len(report['loci'])==len(ws)==7
    for locus,w in zip(report['loci'],ws,strict=True):root_check(locus,Q(w),p['root_bits']);counts['interaction_loci_checked']+=1
    expected={'source_views':147,'source_states_preserved':1470,'marginal_statuses':dict(Counter(r['status'] for r in report['rows'])),'interaction_locus_statuses':dict(Counter(r['status'] for r in report['loci'])),
        'finite_negative_witnesses':counts['finite_negative_witnesses'],'continuous_negative_quartic_mean_bands':sum(r.get('negative_quartic_open_mean_bands',0) for r in report['loci']),'continuous_positive_quartic_mean_bands':sum(r.get('positive_quartic_open_mean_band',0) for r in report['loci'])}
    assert report['counts']==expected;independent_process();return dict(counts)
