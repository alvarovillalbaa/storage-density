"""Separate root bisection,Chebyshev moments and tenth-order energy readback."""
from collections import Counter
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import sys
import sixth_records as record

def add(a,b):return a[0]+b[0],a[1]+b[1]
def multiply(a,b):
    values=[x*y for x in a for y in b];return min(values),max(values)
def scale(x,a):return multiply((Q(x),Q(x)),a)
def rounded(a,bits=192):
    scale=2**bits
    return Q((a[0]*scale).__floor__(),scale),Q((a[1]*scale).__ceil__(),scale)
def minus(a):return -a[1],-a[0]
def subtract(a,b):return add(a,minus(b))
def divide(a,b):
    assert b[0]*b[1]>0;values=[x/y for x in a for y in b];return min(values),max(values)
def power(a,n):
    if n==0:return Q(1),Q(1)
    values=[a[0]**n,a[1]**n]
    if n%2==0 and a[0]<=0<=a[1]:values.append(Q(0))
    return min(values),max(values)
def total(values):
    out=(Q(0),Q(0))
    for value in values:out=add(out,value)
    return out
def outer(submitted,actual):
    a,b=map(Q,submitted);assert a<=actual[0]<=actual[1]<=b;return a,b
def independent_process():
    forbidden={record.HERE/'sixth_model.py',record.HERE/'sixth_interval.py',record.HERE/'study.py'}
    assert all(not getattr(m,'__file__',None) or Path(m.__file__).resolve() not in forbidden for m in list(sys.modules.values())),'new primary imported'

def root(w,bits):
    lo,hi=1/(2*w),Q(1,4);p=lambda x:36*w*x*x-(12*w+22)*x+7
    assert w>2 and p(lo)>0>p(hi)
    for _ in range(bits):
        middle=(lo+hi)/2;value=p(middle)
        if value==0:return middle,middle
        if value>0:lo=middle
        else:hi=middle
    return lo,hi

def sqrt_point(value,bits):
    lo,hi=Q(0),Q(1);assert 0<value<1
    for _ in range(bits):
        middle=(lo+hi)/2
        if middle*middle==value:return middle,middle
        if middle*middle<value:lo=middle
        else:hi=middle
    return lo,hi

def parameters(w,side,bits):
    q=root(w,bits);low=sqrt_point(1-4*q[1],bits)[0];high=sqrt_point(1-4*q[0],bits)[1]
    r=(-high,-low) if side=='lower' else (low,high);m=scale(Q(1,2),add((Q(1),Q(1)),r));one=(Q(1),Q(1))
    v=subtract(one,scale(3,q));z=subtract(one,scale(4,q));b=divide(z,scale(6,multiply(q,v)))
    d=minus(divide(v,scale(2,multiply(q,r))));e=divide(power(v,2),scale(8,multiply(power(q,2),z)))
    numerator=add(subtract(one,scale(9,q)),subtract(scale(29,power(q,2)),scale(31,power(q,3))))
    sixth=divide(numerator,scale(192,multiply(power(q,5),z)))
    return q,m,rounded(b),rounded(d),rounded(e),rounded(sixth)

def moments(a,t,v,order):
    # Chebyshev polynomials T2=2z^2-1,T3=4z^3-3z.
    field=[minus(t),subtract(a,scale(3,v)),scale(2,t),scale(4,v)];poly=[(Q(1),Q(1))];out=[]
    for _ in range(order):
        result=[(Q(0),Q(0))]*(len(poly)+3)
        for i,x in enumerate(poly):
            for j,y in enumerate(field):result[i+j]=add(result[i+j],multiply(x,y))
        poly=result;out.append(total(scale(Q(comb(i,i//2),2**i),v) for i,v in enumerate(poly) if i%2==0))
    return out

def energy(m,w,b,a,t,v):
    rho=max(map(abs,a))+max(map(abs,t))+max(map(abs,v));assert rho<min(m[0],1-m[1]);one=(Q(1),Q(1))
    value=multiply(b,total([scale(Q(1,4),power(a,2)),power(t,2),scale(Q(9,4),power(v,2))]));ms=moments(a,t,v,10)
    for n in range(2,11):
        coefficient=scale(Q(1,n*(n-1)),add(divide((Q((-1)**n),Q((-1)**n)),power(m,n-1)),divide(one,power(subtract(one,m),n-1))))
        if n==2:coefficient=subtract(coefficient,(w,w))
        value=add(value,multiply(rounded(coefficient),ms[n-1]))
    remainder=(1/(m[0]-rho)**10+1/(1-m[1]-rho)**10)*rho**11/110
    return value[0]-remainder,value[1]+remainder

def polynomial_add(a,b):return [(a[i] if i<len(a) else Q(0))+(b[i] if i<len(b) else Q(0)) for i in range(max(len(a),len(b)))]
def polynomial_mul(a,b):
    out=[Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out
def global_proof(proof):
    assert proof['q_domain']==['0','1/4'] and proof['q_domain_open'] is True and proof['denominator']=='192*q^5*(1-4*q)'
    p=[Q(1),Q(-3)];v=[Q(1),Q(-2)];z=[Q(1),Q(-4)]
    numerator=polynomial_add([5*x for x in polynomial_mul(polynomial_mul(p,p),p)],[-6*x for x in polynomial_mul(polynomial_mul(p,v),z)])
    numerator=polynomial_add(numerator,[2*x for x in polynomial_mul([Q(1),Q(-5),Q(5)],z)])
    assert list(map(Q,proof['numerator_power_coefficients']))==numerator==[1,-9,29,-31]
    coefficients=list(map(Q,proof['Bernstein_coefficients_on_t_equals_4q']));assert len(coefficients)==4 and min(coefficients)>0
    recovered=[Q(0)]*4
    for i,b in enumerate(coefficients):
        for j in range(4-i):recovered[i+j]+=b*comb(3,i)*comb(3-i,j)*(-1)**j
    assert recovered==[numerator[i]/4**i for i in range(4)]
    assert proof['full_complement_controlled'] is True and proof['all_positive_b_zero_quartic_points']=='STRICT_LOCAL_UNIFORM_MINIMUM' and proof['w_equals_2_endpoint_included'] is False and proof['global_phase_map_solved'] is False
    assert proof['sixth_order_identity']=='Q6=(1-9*q+29*q^2-31*q^3)/(192*q^5*(1-4*q))'

def verify(report,p,pin):
    independent_process();parent=record.cohort();assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin and report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json')
    assert report['limits']==p['limits'] and report['units']=={'mean':'1','w':'1','b':'1','free_energy':'1','amplitude':'1'} and report['new_measurements']==0 and report['operating_authority']=='none'
    assert report['source_view_ids']==[r['view_id'] for r in parent['rows']] and report['source_state_ids']==[r['case_id'] for r in parent['source_rows']] and report['source_state_payload_sha256']==record.digest(record.encoded(parent['source_rows']))
    global_proof(report['proof']);counts=Counter({'positive_global_Bernstein_coefficients':4,'source_views_preserved':147,'source_states_preserved':1470})
    expected=[(locus,side) for locus in parent['loci'] if locus['status']=='CONTINUOUS_LOCUS_ENCLOSED' for side in ['lower','upper']];assert len(report['boundaries'])==len(expected)==8
    for row,(locus,side) in zip(report['boundaries'],expected,strict=True):
        w=Q(locus['w']);assert row['boundary_id']=='w'+str(w)+':'+side and row['w']==str(w) and row['side']==side and row['parent_locus']==locus and row['classification']=='ZERO_QUARTIC_STRICT_LOCAL_MINIMUM' and row['global_minimum_status']=='NOT_ASSESSED_BY_LOCAL_REDUCTION'
        q,m,b,d,e,sixth=parameters(w,side,p['audit_root_bits']);outer(row['q_interval'],q);outer(row['mean_interval'],m);assert row['q_interval']==locus['q_interval'] and row['mean_interval']==locus['lower_mean_zero_quartic_interval' if side=='lower' else 'upper_mean_zero_quartic_interval']
        c=row['coefficients'];outer(c['b_interval'],b);outer(c['d_interval'],d);outer(c['e_interval'],e);outer(c['sixth_interval'],sixth);outer(c['complement_coercivity_normalized'],scale(Q(3,8),b));outer(c['quartic_interval'],(Q(0),Q(0)))
        one=(Q(1),Q(1));r=subtract(scale(2,m),one);f4=scale(2,divide(subtract(one,scale(3,q)),power(q,3)));f5=scale(6,divide(multiply(r,subtract(one,scale(2,q))),power(q,4)));f6=scale(24,divide(add(subtract(one,scale(5,q)),scale(5,power(q,2))),power(q,5)));g=scale(Q(-1,24),f4)
        outer(c['third_mode_linear_coefficient'],g)
        terms=[scale(2,multiply(b,power(e,2))),multiply(g,e),scale(Q(1,16),multiply(f4,power(d,2))),scale(Q(1,96),multiply(f5,d)),scale(Q(1,2304),f6)]
        assert len(c['sixth_terms'])==5
        for submitted,true in zip(c['sixth_terms'],terms,strict=True):outer(submitted,true)
        assert total([tuple(map(Q,t)) for t in c['sixth_terms']])==tuple(map(Q,c['sixth_interval']))
        assert Q(c['sixth_interval'][0])>0 and Q(c['b_interval'][0])>0
        base=Q(row['amplitude_base']);coarse_m=list(map(Q,row['mean_interval']));delta=min(coarse_m[0],1-coarse_m[1]);scaled=delta*2**p['amplitude_base_bits'];assert base==Q(scaled.numerator//scaled.denominator,2**p['amplitude_base_bits'])>0
        assert [t['amplitude_step'] for t in row['trials']]==p['amplitude_steps']
        for trial,k in zip(row['trials'],p['amplitude_steps'],strict=True):
            a=base/2**k;assert Q(trial['amplitude'])==a;t=scale(a*a,d);v=scale(a**3,e);outer(trial['second_amplitude_interval'],t);outer(trial['third_amplitude_interval'],v)
            rho=a+max(abs(Q(x)) for x in trial['second_amplitude_interval'])+max(abs(Q(x)) for x in trial['third_amplitude_interval']);assert Q(trial['rho_bound'])==rho<delta
            checked=energy(m,w,b,(a,a),t,v);lo,hi=outer(trial['energy_interval'],checked);poly=list(map(Q,trial['Taylor8_interval']));remainder=Q(trial['remainder9']);assert [poly[0]-remainder,poly[1]+remainder]==[lo,hi] and remainder>0
            status='POSITIVE_ENERGY' if lo>0 else 'NEGATIVE_ENERGY' if hi<0 else 'ENERGY_SIGN_UNRESOLVED';assert trial['status']==status and list(map(Q,trial['scaled_energy_interval']))==[lo/a**6,hi/a**6];counts['Taylor10_finite_energy_intervals']+=1
        counts['algebraic_zero_quartic_boundaries']+=1;counts['positive_sixth_order_enclosures']+=1
    interactions=[{'w':l['w'],'parent_status':l['status'],'boundary_views':2 if l['status']=='CONTINUOUS_LOCUS_ENCLOSED' else 0} for l in parent['loci']];assert report['interactions']==interactions
    summary={'source_views_preserved':147,'source_states_preserved':1470,'inherited_interactions':7,'boundary_views':8,'boundary_statuses':dict(Counter(r['classification'] for r in report['boundaries'])),
        'fixed_finite_trials':sum(len(r['trials']) for r in report['boundaries']),'finite_trial_statuses':dict(Counter(t['status'] for r in report['boundaries'] for t in r['trials']))}
    assert report['counts']==summary;independent_process();return dict(counts)
