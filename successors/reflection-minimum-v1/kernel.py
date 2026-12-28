"""Exact reflection gates, unchanged-source overlays and even-cosine energy probes."""
from collections import Counter
from fractions import Fraction as Q
from math import comb
import record

def dyadic(lo,hi,bits):
    S=1<<bits;a,b=lo*S,hi*S
    return [Q(a.numerator//a.denominator,S),Q(-(-b.numerator//b.denominator),S)]
def cosine_energy(w,b,e,terms=48,bits=96):
    if w<0 or b<=0 or not 0<e<Q(1,2) or terms<1:raise ValueError('positive stiffness/interior cosine amplitude')
    value=sum(Q(comb(2*n,n),2*n*(2*n-1))*e**(2*n) for n in range(1,terms+1))+(b-w/2)*e*e
    r=4*e*e;tail=r**(terms+1)/(2*(terms+1)*(2*terms+1)*(1-r))
    return dyadic(value,value+tail,bits)
def sign(v):return 'NEGATIVE' if v[1]<0 else 'POSITIVE' if v[0]>0 else 'INDETERMINATE'
def classify_branch(w,b):
    if w<=2 or len(b)!=2 or not 0<b[0]<=b[1]:raise ValueError('positive accepted stationary branch')
    gate=(w-2)/2
    return 'GLOBAL_MINIMUM_PAIR_UP_TO_REFLECTION' if b[0]>=gate else 'ANTISYMMETRIC_CLASS_MINIMUM_ONLY' if b[1]<gate else 'GLOBAL_PROJECTION_GATE_NUMERICALLY_UNRESOLVED'
def half_mean_state(w,b,mean=Q(1,2)):
    if w<0 or b<=0 or mean!=Q(1,2):raise ValueError('mean-half positive-stiffness model only')
    if w<=2 or b>=2*(w-2):return 'UNIFORM_UNIQUE_GLOBAL_MINIMUM_BY_CENTER_THEOREM'
    if b>=(w-2)/2:return 'TWO_REFLECTED_GLOBAL_FUNDAMENTALS_IDENTIFIED_IMPLICITLY'
    return 'BELOW_REFLECTION_GATE_GENERAL_GLOBAL_SHAPE_UNRESOLVED'
def sharpness_rows(p):
    rows=[]
    for ws in p['probe_interactions']:
        w=Q(ws);gate=(w-2)/2
        for ratio_s in p['probe_gate_multipliers']:
            ratio=Q(ratio_s);b=gate*ratio
            for es in p['probe_amplitudes']:
                e=Q(es);energy=cosine_energy(w,b,e,p['primary']['entropy_terms'],p['primary']['outward_dyadic_bits']);state=sign(energy)
                lower=(b-(w-2)/2)*e*e+e**4/2
                if energy[1]<lower:raise ValueError('projection lower contradicts cosine energy')
                rows.append({'probe_id':len(rows),'w':ws,'stiffness':b,'gate_multiplier':ratio_s,'amplitude':es,'mode_index':2,'mean_exact':'1/2','odd_projection_exact':'uniform1/2','even_norm_squared':e*e/2,'even_fourth_integral':3*e**4/8,'projection_lower_bound':lower,'energy_minus_uniform_interval':energy,'numerical_energy_sign':state,
                    'projection_effect':'RAISES_ENERGY_BELOW_GATE' if state=='NEGATIVE' else 'STRICTLY_REDUCES_ENERGY' if state=='POSITIVE' else 'NUMERICAL_EFFECT_UNRESOLVED','universal_projection_gate_holds':b>=gate})
    return rows
def execute(p):
    old,source=record.parents();cards=[];slots=[]
    for index,c in enumerate(old['cards']):
        w=Q(c['w']);row={'card_index':index,'card_id':c['id'],'w':c['w'],'amplitude':c['delta'],'accepted_card_sha256':record.digest(c),'accepted_status':c['status'],'accepted_b_interval':c.get('b'),'accepted_energy_change_interval':c.get('energy_change'),'accepted_numeric_energy_sign':c.get('numeric_energy_sign'),'accepted_global_status':c.get('fundamental_global_minimum_status'),'projection_gate':(w-2)/2,'projection_quadratic_margin_interval':None,'new_global_status':'NO_ACCEPTED_STATIONARY_BRANCH','antisymmetric_class_minimum':False,'global_minimizer_orientations':None,'actual_b_strictly_subcritical_by_parent_theorem':False}
        if c['status']=='STATIONARY_BRANCH':
            b=list(map(Q,c['b']));status=classify_branch(w,b)
            if Q(c['endpoint'][0])<=0 or c['mean_exact']!='1/2' or c['mu_exact']!='0' or c['fundamental_global_minimum_status']!='NOT_DETERMINED':raise ValueError('accepted exact stationary family')
            row.update(new_global_status=status,antisymmetric_class_minimum=True,global_minimizer_orientations=2 if status=='GLOBAL_MINIMUM_PAIR_UP_TO_REFLECTION' else None,actual_b_strictly_subcritical_by_parent_theorem=True,projection_quadratic_margin_interval=[2*b[0]-(w-2),2*b[1]-(w-2)])
        cards.append(row)
        byn={r['n']:r for r in c['replications']}
        for n in [1,2,3]:
            r=byn.get(n);status='NO_ACCEPTED_STATIONARY_BRANCH' if r is None else row['new_global_status'] if n==1 else 'NON_GLOBAL_BY_ACCEPTED_STRETCHED_COMPETITOR'
            if r is not None and n>=2 and (r['global_status']!='EXCLUDED_BY_STRETCHED_COMPETITOR' or Q(r['competitor_minus_replica_energy'][1])>=0):raise ValueError('accepted strict competitor')
            slots.append({'slot_id':len(slots),'card_index':index,'card_id':c['id'],'replication':n,'accepted_replication':r,'new_global_status':status})
    half=[]
    for index,s in enumerate(source['source_states']):
        if Q(s['mean'])==Q(1,2):half.append({'source_state_index':index,'accepted_source_state':s,'new_mean_half_minimizer_class':half_mean_state(Q(s['w']),Q(s['b']))})
    probes=sharpness_rows(p)
    counts={'stationary_amplitude_cards':len(cards),'replication_slots':len(slots),'accepted_source_views':len(source['views']),'accepted_source_states':len(source['source_states']),'half_mean_source_states':len(half),'sharpness_probes':len(probes),
        'new_fundamental_global_statuses':dict(Counter(c['new_global_status'] for c in cards)),'new_replication_global_statuses':dict(Counter(s['new_global_status'] for s in slots)),'retained_numeric_fundamental_signs':dict(Counter(c['accepted_numeric_energy_sign'] for c in cards if c['accepted_numeric_energy_sign'] is not None)),
        'half_mean_minimizer_classes':dict(Counter(s['new_mean_half_minimizer_class'] for s in half)),'probe_projection_effects':dict(Counter(c['projection_effect'] for c in probes))}
    if (len(cards),len(slots),len(half),len(probes))!=(42,126,70,36):raise ValueError('complete reflection matrix')
    return {'version':record.VERSION,'status':'PASS','parent_pins':record.PINS,'accepted_source_views_sha256':record.digest(source['views']),'accepted_source_states_sha256':record.digest(source['source_states']),'source_views':[{k:v[k] for k in ['view_id','w','mean','all_field_critical_status','new_critical_b_interval']} for v in source['views']],
        'source_states':source['source_states'],'stationary_cards':cards,'replications':slots,'half_mean_states':half,'sharpness_probes':probes,'counts':counts,'units':p['units'],'limits':p['limits'],'mean_half_global_projection_theorem':True,'antisymmetric_fundamental_minimum_theorem':True,'universal_projection_gate_sharp':True,'all_positive_stiffness_global_fundamental_claimed':False,'physical_validation':False,'new_measurements':0,'operating_authority':'none'}
