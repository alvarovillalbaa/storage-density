"""Independent integrated potential, pi identity and continuum certificates."""
from collections import Counter
from fractions import Fraction as Q
from math import isqrt
from functools import lru_cache
from pathlib import Path
import sys
import cosine_records as record
import cosine_inputs as source

PARENT=record.OWNER/'successors/off-half-support-v1';sys.path.insert(0,str(PARENT))
log_audit=record.module('_competitor_log_audit',PARENT/'audit-correction-v1.0.1/corrected_support_audit.py')
PAIRS=list(map(Q,['1/1000','1/100','1/20','1/10','1/5','1/3','2/5','9/20']))

def independent_process():
    forbidden={record.HERE/'cosine_math.py',record.HERE/'study.py',record.OWNER/'successors/global-energy-v1/bounds.py'}
    for module in list(sys.modules.values()):
        path=getattr(module,'__file__',None)
        if path and Path(path).resolve() in forbidden:raise AssertionError('audit imported producer')

def enclosed(stored,independent):
    a,b=map(Q,stored);c,d=independent;assert a<=c<=d<=b;return a,b

@lru_cache(None)
def potential(w,c):
    a,b=log_audit.log_interval(c);x,y=log_audit.log_interval(1-c);h=w*c*(1-c)
    return c*a+(1-c)*x+h,c*b+(1-c)*y+h

@lru_cache(None)
def pair_integral(w,l):
    d=1-2*l;z=l*(1-l);scale=2**96;n=isqrt(z.numerator*scale*scale//z.denominator)
    q0=2*Q(n,scale);q1=q0 if q0*q0==4*z else q0+Q(2,scale)
    r0,r1=d/(1+q1),d/(1+q0)
    ln2=log_audit.log_interval(Q(2))
    def entropy(r):
        lo,hi=log_audit.log_interval(1+r*r);rational=2*r*r/(1+r*r)
        return rational-ln2[1]-hi,rational-ln2[0]-lo
    avg0=entropy(r0)[0]+w*(Q(1,4)-d*d/8);avg1=entropy(r1)[1]+w*(Q(1,4)-d*d/8)
    f0,f1=potential(w,l)
    return avg0-f1,avg1-f0

def paired_order(a,b):
    if a['status']=='INELIGIBLE_INVENTORY':assert b['status']==a['status'];return 'INELIGIBLE_INVENTORY'
    x,y=map(Q,a['family_min_energy_interval']);u,v=map(Q,b['family_min_energy_interval'])
    if y<u:return 'COSINE_STRICTLY_LOWER'
    if v<x:return 'LINEAR_STRICTLY_LOWER'
    return 'OVERLAPPING_ENCLOSURES'

def verify(report,trials,p,pin,counts):
    independent_process();cases,parents,linear=source.cohort();co=report['coefficients']
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json')
    assert report['new_source_states']==report['new_measurements']==0 and report['operating_authority']=='none'
    for k in ['stationary_trial_profiles_claimed','full_miscibility_map_solved','nonlinear_dynamics_or_barriers_computed','physical_validation']:assert report[k] is False
    assert len(report['rows'])==1470 and len(trials)==11760
    ws=list(dict.fromkeys(r['w'] for r in cases));bs=list(dict.fromkeys(r['b'] for r in cases));ms=list(dict.fromkeys(r['mean'] for r in cases))
    assert set(co)=={'uniform_potentials','pair_coefficients','gradients'}
    assert set(co['uniform_potentials'])=={w+':'+m for w in ws for m in ms}
    assert set(co['pair_coefficients'])=={w+':'+str(i) for w in ws for i in range(8)}
    assert set(co['gradients'])=={b+':'+str(i) for b in bs for i in range(8)}
    for w in ws:
        for m in ms:enclosed(co['uniform_potentials'][w+':'+m],potential(Q(w),Q(m)));counts['uniform_potential_cards']+=1
        for i,l in enumerate(PAIRS):
            card=co['pair_coefficients'][w+':'+str(i)];assert set(card)=={'endpoint_potential_interval','ramp_excess_interval','ramp_mean_potential_interval'}
            f0,f1=potential(Q(w),l);a0,a1=pair_integral(Q(w),l)
            enclosed(card['endpoint_potential_interval'],(f0,f1));enclosed(card['ramp_excess_interval'],(a0,a1))
            enclosed(card['ramp_mean_potential_interval'],(f0+a0,f1+a1));counts['independent_integral_cards']+=1
    for b in bs:
        for i,l in enumerate(PAIRS):
            k=Q(b)*(1-2*l)**2/16;assert co['gradients'][b+':'+str(i)]==[str(k),str(k)];counts['gradient_cards']+=1
    for ci,old in enumerate(cases):
        w,b,m=map(Q,[old['w'],old['b'],old['mean']]);first=1/(m*(1-m))-2*w+b;assert first==Q(old['first_hessian'])
        selected=trials[8*ci:8*ci+8];eligible=[]
        for i,(l,row) in enumerate(zip(PAIRS,selected,strict=True)):
            assert row['case_index']==ci and row['pair_index']==i;h=1-l;d=h-l
            if not l<m<h:
                assert row=={'case_index':ci,'pair_index':i,'status':'INELIGIBLE_INVENTORY'};counts['inventory_refusals']+=1;continue
            assert set(row)=={'case_index','pair_index','status','width_cap','width','minimum_term_method','root_product_interval','family_min_energy_interval'}
            cap=2*min((m-l)/d,(h-m)/d);tau=Q(row['width']);assert row['width_cap']==str(cap) and 0<tau<=cap
            left,right=(h-m)/d-tau/2,(m-l)/d-tau/2
            assert min(left,right)>=0 and left+tau+right==1 and left*l+tau/2+right*h==m
            counts['exact_inventory_identities']+=1
            card=co['pair_coefficients'][old['w']+':'+str(i)];a0,a1=map(Q,card['ramp_excess_interval'])
            f0,f1=map(Q,card['endpoint_potential_interval']);u0,u1=map(Q,co['uniform_potentials'][old['w']+':'+old['mean']]);c0,c1=f0-u1,f1-u0
            g0,g1=map(Q,co['gradients'][old['b']+':'+str(i)])
            if a0<=0 or g0>=a0*cap*cap:
                assert row['minimum_term_method']=='AT_CAP' and row['root_product_interval'] is None;lower=c0+a0*cap+g0/cap
                counts['cap_minimum_supports']+=1
            else:
                assert row['minimum_term_method']=='INTERIOR';r0,r1=map(Q,row['root_product_interval']);value=a0*g0
                assert 0<=r0<=r1 and r0*r0<=value<=r1*r1 and r1-r0 in [Q(0),Q(1,2**80)]
                assert (r0*2**80).denominator==1 and (r1*2**80).denominator==1
                lower=c0+2*r0;counts['interior_minimum_supports']+=1
            upper=c1+a1*tau+g1/tau
            assert row['family_min_energy_interval']==[str(lower),str(upper)] and 0<=upper-lower<Q(1,10**16)
            status='LOWER_ENERGY' if upper<0 else 'NONLOWER_WITHIN_FAMILY' if lower>=0 else 'NUMERICALLY_UNRESOLVED'
            assert row['status']==status
            # Independently evaluated actual trial energy lies below the advertised admissible upper bound.
            x0,x1=potential(w,l);y0,y1=potential(w,m);z0,z1=pair_integral(w,l)
            actual_upper=x1-y0+z1*tau+b*d*d/(16*tau);assert actual_upper<=upper
            counts['admissible_upper_witnesses']+=1;eligible.append(row)
        assert eligible
        best=min(eligible,key=lambda r:(Q(r['family_min_energy_interval'][1]),r['pair_index']))
        low=min(eligible,key=lambda r:(Q(r['family_min_energy_interval'][0]),r['pair_index']))
        row=report['rows'][ci];mode=row['negative_mode']
        if first<0:
            assert mode is not None and set(mode)=={'amplitude','halvings','fourth_derivative_upper','energy_change_interval'}
            halvings=mode['halvings'];assert type(halvings) is int and 0<=halvings<=64
            a=min(m,1-m)/2**(halvings+1);assert mode['amplitude']==str(a)
            fourth=2/(m-a)**3+2/(1-m-a)**3;lower=first*a*a/4;upper=lower+fourth*a**4/64
            assert upper<0 and mode['fourth_derivative_upper']==str(fourth) and mode['energy_change_interval']==[str(lower),str(upper)]
            for j in range(halvings):
                previous=min(m,1-m)/2**(j+1);bound=first*previous**2/4+(2/(m-previous)**3+2/(1-m-previous)**3)*previous**4/64
                assert bound>=0
            counts['negative_mode_witnesses']+=1
        else:assert mode is None
        if old['global_status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM':status='UNIFORM_UNIQUE_GLOBAL_MINIMUM';assert first>=0 and Q(best['family_min_energy_interval'][1])>=0
        elif first<0:status='UNIFORM_UNSTABLE_NOT_GLOBAL'
        elif first>0 and Q(best['family_min_energy_interval'][1])<0:status='UNIFORM_STRICT_LOCAL_NOT_GLOBAL'
        elif first>0:status='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED'
        else:status='UNIFORM_MARGINAL_GLOBAL_UNRESOLVED'
        alone=status
        if status=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED' and parents[ci]['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL':status=parents[ci]['status']
        expected={'case_id':old['case_id'],'w':old['w'],'b':old['b'],'mean':old['mean'],'parent_global_status':old['global_status'],
            'parent_linear_status':old['parent_linear_status'],'first_hessian':old['first_hessian'],'status':status,
            'parent_competitor_status':parents[ci]['status'],'cosine_alone_status':alone,
            'best_pair_index':best['pair_index'],'best_lower_pair_index':low['pair_index'],'negative_mode':mode,
            'family_statuses':dict(Counter(r['status'] for r in selected))}
        assert row==expected;counts['state_classifications']+=1
    expected_counts={'states':1470,'trial_slots':11760,'trial_statuses':dict(Counter(r['status'] for r in trials)),
        'state_statuses':dict(Counter(r['status'] for r in report['rows'])),'negative_mode_witnesses':sum(r['negative_mode'] is not None for r in report['rows']),
        'uniform_potential_cards':147,'pair_coefficient_cards':56,'gradient_cards':80,
        'paired_trial_order':dict(Counter(paired_order(a,b) for a,b in zip(trials,linear,strict=True))),
        'new_strict_local_exclusions':sum(a['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL' and b['status']=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED' for a,b in zip(report['rows'],parents,strict=True))}
    assert report['counts']==expected_counts
    assert record.digest(record.encoded(trials))==report['trial_payload_sha256'] and len(record.encoded(trials))==report['trial_payload_bytes']
    independent_process();return expected_counts
