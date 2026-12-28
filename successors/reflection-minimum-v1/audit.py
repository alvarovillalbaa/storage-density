"""Separate closed-form cosine entropy and exact reflection/source gate audit."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
from math import isqrt
import sys
import record

BITS=192;SCALE=1<<BITS
def need(ok,message):
    if not ok:raise ValueError(message)
def down(x):
    x=Q(x)*SCALE;return Q(x.numerator//x.denominator,SCALE)
def up(x):return -down(-Q(x))
class I:
    def __init__(self,lo,hi=None):
        self.lo,self.hi=down(lo),up(lo if hi is None else hi);need(self.lo<=self.hi,'ordered interval')
    def __add__(self,b):
        b=box(b);return I(self.lo+b.lo,self.hi+b.hi)
    __radd__=__add__
    def __neg__(self):return I(-self.hi,-self.lo)
    def __sub__(self,b):return self+-box(b)
    def __rsub__(self,b):return box(b)+-self
    def __mul__(self,b):
        b=box(b);values=[x*y for x in (self.lo,self.hi) for y in (b.lo,b.hi)];return I(min(values),max(values))
    __rmul__=__mul__
    def __truediv__(self,b):
        b=box(b);need(not b.lo<=0<=b.hi,'nonzero interval divisor');return self*I(1/b.hi,1/b.lo)
def box(x):return x if isinstance(x,I) else I(x)
def sqrt(x):
    need(x.lo>=0,'nonnegative square root')
    def lower(v):return Q(isqrt(v.numerator*SCALE*SCALE//v.denominator),SCALE)
    lo,hi=lower(x.lo),lower(x.hi)
    return I(lo,hi if hi*hi==x.hi else hi+Q(1,SCALE))
def log_point(x,terms):
    need(x>0,'positive logarithm');z=I((x-1)/(x+1));term=z;total=I(0);sq=z*z
    for n in range(terms):total=total+term/(2*n+1);term=term*sq
    rho=max(abs(z.lo),abs(z.hi));tail=2*rho**(2*terms+1)/((2*terms+1)*(1-rho*rho))
    return I((2*total).lo-tail,(2*total).hi+tail)
def logarithm(x,terms):return I(log_point(x.lo,terms).lo,log_point(x.hi,terms).hi)
def independent_cosine_energy(w,b,e,p):
    # Fourier factorization of 1+2e*cos(theta), not the primary entropy expansion.
    r=sqrt(I(1-4*e*e));entropy=logarithm((1+r)/2,p['audit']['logarithm_terms'])+1-r
    return entropy+(b-w/2)*e*e
def mean_half_class(w,b):
    if w<=2:return 'UNIFORM_UNIQUE_GLOBAL_MINIMUM_BY_CENTER_THEOREM'
    if b/2>=w-2:return 'UNIFORM_UNIQUE_GLOBAL_MINIMUM_BY_CENTER_THEOREM'
    if 2*b>=w-2:return 'TWO_REFLECTED_GLOBAL_FUNDAMENTALS_IDENTIFIED_IMPLICITLY'
    return 'BELOW_REFLECTION_GATE_GENERAL_GLOBAL_SHAPE_UNRESOLVED'
def verify(d,pin,study_sha):
    p=record.checked(pin);old,source=record.parents();need(not any(n in sys.modules for n in ['kernel','study']),'new primary imported')
    cards=[];slots=[];closed_checks=0
    for index,c in enumerate(old['cards']):
        w=Q(c['w']);A=w-2;row={'card_index':index,'card_id':c['id'],'w':c['w'],'amplitude':c['delta'],'accepted_card_sha256':record.digest(c),'accepted_status':c['status'],'accepted_b_interval':c.get('b'),'accepted_energy_change_interval':c.get('energy_change'),'accepted_numeric_energy_sign':c.get('numeric_energy_sign'),'accepted_global_status':c.get('fundamental_global_minimum_status'),'projection_gate':A/2,'projection_quadratic_margin_interval':None,'new_global_status':'NO_ACCEPTED_STATIONARY_BRANCH','antisymmetric_class_minimum':False,'global_minimizer_orientations':None,'actual_b_strictly_subcritical_by_parent_theorem':False}
        if c['status']=='STATIONARY_BRANCH':
            lo,hi=map(Q,c['b']);need(w>2 and 0<lo<=hi and Q(c['endpoint'][0])>0 and c['mean_exact']=='1/2' and c['mu_exact']=='0' and c['fundamental_global_minimum_status']=='NOT_DETERMINED','accepted interior period family')
            status='GLOBAL_MINIMUM_PAIR_UP_TO_REFLECTION' if 2*lo>=A else 'ANTISYMMETRIC_CLASS_MINIMUM_ONLY' if 2*hi<A else 'GLOBAL_PROJECTION_GATE_NUMERICALLY_UNRESOLVED'
            row.update(new_global_status=status,antisymmetric_class_minimum=True,global_minimizer_orientations=2 if status=='GLOBAL_MINIMUM_PAIR_UP_TO_REFLECTION' else None,actual_b_strictly_subcritical_by_parent_theorem=True,projection_quadratic_margin_interval=[lo+lo-A,hi+hi-A])
        cards.append(row);oldslots={r['n']:r for r in c['replications']}
        for n in range(1,4):
            inherited=oldslots.get(n)
            if inherited is None:status='NO_ACCEPTED_STATIONARY_BRANCH'
            elif n==1:status=row['new_global_status']
            else:
                need(inherited['global_status']=='EXCLUDED_BY_STRETCHED_COMPETITOR' and Q(inherited['competitor_minus_replica_energy'][1])<0,'accepted replica exclusion');status='NON_GLOBAL_BY_ACCEPTED_STRETCHED_COMPETITOR'
            slots.append({'slot_id':len(slots),'card_index':index,'card_id':c['id'],'replication':n,'accepted_replication':inherited,'new_global_status':status})
    half=[{'source_state_index':index,'accepted_source_state':s,'new_mean_half_minimizer_class':mean_half_class(Q(s['w']),Q(s['b']))} for index,s in enumerate(source['source_states']) if Q(s['mean'])==Q(1,2)]
    need(len(d['sharpness_probes'])==36,'all authored sharpness roles');probes=[]
    for ws in p['probe_interactions']:
        w=Q(ws);A=w-2
        for ratio_s in p['probe_gate_multipliers']:
            b=A*Q(ratio_s)/2
            for es in p['probe_amplitudes']:
                e=Q(es);observed=d['sharpness_probes'][len(probes)];lo,hi=map(Q,observed['energy_minus_uniform_interval']);value=independent_cosine_energy(w,b,e,p)
                need(lo<=value.lo<=value.hi<=hi,'independent root/log cosine integral not contained');closed_checks+=1
                need(hi-lo<=Q(2,1<<p['primary']['outward_dyadic_bits']),'registered numerical probe width')
                sign='NEGATIVE' if hi<0 else 'POSITIVE' if lo>0 else 'INDETERMINATE';lower=(2*b-A)*e*e/2+e**4/2
                need(lower<=value.lo,'analytic quartic projection lower exceeds independent energy')
                probes.append({'probe_id':len(probes),'w':ws,'stiffness':b,'gate_multiplier':ratio_s,'amplitude':es,'mode_index':2,'mean_exact':'1/2','odd_projection_exact':'uniform1/2','even_norm_squared':e*e/2,'even_fourth_integral':3*e**4/8,'projection_lower_bound':lower,'energy_minus_uniform_interval':[lo,hi],'numerical_energy_sign':sign,'projection_effect':'RAISES_ENERGY_BELOW_GATE' if sign=='NEGATIVE' else 'STRICTLY_REDUCES_ENERGY' if sign=='POSITIVE' else 'NUMERICAL_EFFECT_UNRESOLVED','universal_projection_gate_holds':2*b>=A})
    counts={'stationary_amplitude_cards':len(cards),'replication_slots':len(slots),'accepted_source_views':len(source['views']),'accepted_source_states':len(source['source_states']),'half_mean_source_states':len(half),'sharpness_probes':len(probes),'new_fundamental_global_statuses':dict(Counter(c['new_global_status'] for c in cards)),'new_replication_global_statuses':dict(Counter(s['new_global_status'] for s in slots)),'retained_numeric_fundamental_signs':dict(Counter(c['accepted_numeric_energy_sign'] for c in cards if c['accepted_numeric_energy_sign'] is not None)),'half_mean_minimizer_classes':dict(Counter(s['new_mean_half_minimizer_class'] for s in half)),'probe_projection_effects':dict(Counter(c['projection_effect'] for c in probes))}
    expected={'version':record.VERSION,'status':'PASS','parent_pins':record.PINS,'accepted_source_views_sha256':record.digest(source['views']),'accepted_source_states_sha256':record.digest(source['source_states']),'source_views':[{k:v[k] for k in ['view_id','w','mean','all_field_critical_status','new_critical_b_interval']} for v in source['views']],'source_states':source['source_states'],'stationary_cards':cards,'replications':slots,'half_mean_states':half,'sharpness_probes':probes,'counts':counts,'units':p['units'],'limits':p['limits'],'mean_half_global_projection_theorem':True,'antisymmetric_fundamental_minimum_theorem':True,'universal_projection_gate_sharp':True,'all_positive_stiffness_global_fundamental_claimed':False,'physical_validation':False,'new_measurements':0,'operating_authority':'none','freeze_sha256':pin}
    need(d==record.pack(expected),'complete source/gate/replica/probe/claim report differs')
    need((len(cards),len(slots),len(half),closed_checks)==(42,126,70,36),'complete reflection matrix')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'counts':counts,'independent_closed_form_cosine_integrals_contained':closed_checks,'fundamental_gate_cards_rebuilt':42,'replication_roles_rebuilt':126,'half_mean_grid_roles_rebuilt':70,'source_views_reopened':147,'source_states_reopened':1470,'primary_imported':False,'accepted_period_intervals_not_recomputed':True,'shared_Fraction_source_IO_and_global_variational_proof':True,'formal_proof_checker':False,'physical_validation':False}

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('mode',choices=['capture','replay']);cli.add_argument('--freeze-sha256',required=True);cli.add_argument('--study-sha256',required=True);cli.add_argument('--audit-sha256');a=cli.parse_args();need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study identity')
    if a.mode=='capture':record.write(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    r=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256,a.study_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,r)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(r):raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','audit_sha256':record.sha(path),'counts':r['counts']}))
