"""Independent curvature-kernel integration and finite-family certificate checks."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys
import endpoint_records as record
import endpoint_inputs as source

PARENT=record.OWNER/'successors/off-half-support-v1';sys.path.insert(0,str(PARENT))
logarithm=record.module('_endpoint_independent_log',PARENT/'audit-correction-v1.0.1/corrected_support_audit.py')

def independent_process():
    forbidden={record.HERE/'endpoint_math.py',record.HERE/'study.py',record.OWNER/'successors/global-energy-v1/bounds.py'}
    for module in list(sys.modules.values()):
        path=getattr(module,'__file__',None)
        if path and Path(path).resolve() in forbidden:raise AssertionError('audit imported primary')

def enclosed(stored,inside):
    a,b=map(Q,stored);c,d=inside;assert a<=c<=d<=b;return a,b

@lru_cache(None)
def potential(w,c):
    a,b=logarithm.log_interval(c);x,y=logarithm.log_interval(1-c);v=w*c*(1-c)
    return c*a+(1-c)*x+v,c*b+(1-c)*y+v

@lru_cache(None)
def excess(w,l,h):
    d=h-l;a,b=logarithm.log_interval(h/l);c,e=logarithm.log_interval((1-l)/(1-h));v=-Q(1,2)+w*d*d/6
    return v+(l*h*a+(1-l)*(1-h)*c)/(2*d),v+(l*h*b+(1-l)*(1-h)*e)/(2*d)

@lru_cache(None)
def pi_interval():
    lo=hi=Q(0)
    for x in [Q(1,2),Q(1,3)]:
        term=x;s=Q(0)
        for j in range(64):s+=term/(2*j+1);term*=-x*x
        other=s+term/129;lo+=min(s,other);hi+=max(s,other)
    return 4*lo,4*hi

def minimum_interval(rows):
    good=[r for r in rows if r['status']!='INELIGIBLE_INVENTORY'];assert good
    return [min(Q(r['family_min_energy_interval'][k]) for r in good) for k in [0,1]]

def verify(report,trials,p,pin,counts):
    independent_process();prior,targets=source.cohort();knots=list(map(Q,p['endpoint_knots']))
    expected_knots={Q(r['mean']) for r in prior}|set(source.LEGACY)|{1-l for l in source.LEGACY}
    assert knots==sorted(expected_knots) and len(knots)==25
    pairs=[]
    for i,l in enumerate(knots):
        for h in knots[i+1:]:pairs.append({'l':str(l),'h':str(h),'symmetric':l+h==1,'legacy_symmetric':l+h==1 and l in source.LEGACY})
    assert len(pairs)==300 and sum(x['symmetric'] for x in pairs)==12 and sum(x['legacy_symmetric'] for x in pairs)==8
    assert report['pairs']==pairs and report['target_case_ids']==[prior[i]['case_id'] for i in targets]
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['limits']==p['limits']
    assert report['new_source_states']==report['new_measurements']==0 and report['operating_authority']=='none'
    for key in ['physical_validation','stationary_profiles_claimed','full_miscibility_map_solved','continuous_endpoint_optimization_claimed']:assert report[key] is False
    assert len(report['rows'])==1470 and len(trials)==28200
    ws=list(dict.fromkeys(prior[i]['w'] for i in targets));bs=list(dict.fromkeys(prior[i]['b'] for i in targets));co=report['coefficients']
    assert set(co)=={'potentials','pair_integrals','gradients'}
    assert set(co['potentials'])=={w+':'+str(x) for w in ws for x in knots}
    assert set(co['pair_integrals'])=={w+':'+str(i) for w in ws for i in range(300)}
    assert set(co['gradients'])=={b+':'+str(i) for b in bs for i in range(300)}
    for w in ws:
        for x in knots:enclosed(co['potentials'][w+':'+str(x)],potential(Q(w),x));counts['potential_cards']+=1
        for i,pair in enumerate(pairs):
            l,h=Q(pair['l']),Q(pair['h']);card=co['pair_integrals'][w+':'+str(i)]
            assert set(card)=={'ramp_mean_potential_interval','ramp_excess_interval'}
            a0,a1=excess(Q(w),l,h);f0,f1=potential(Q(w),l);g0,g1=potential(Q(w),h)
            enclosed(card['ramp_excess_interval'],(a0,a1));enclosed(card['ramp_mean_potential_interval'],((f0+g0)/2+a0,(f1+g1)/2+a1));counts['curvature_integral_cards']+=1
    pi0,pi1=pi_interval()
    for b in bs:
        for i,pair in enumerate(pairs):
            l,h=Q(pair['l']),Q(pair['h']);factor=Q(b)*(h-l)**2/2
            enclosed(co['gradients'][b+':'+str(i)],(factor/(pi1*pi1),factor/(pi0*pi0)));counts['gradient_cards']+=1
    target_set=set(targets);ti=0;legacy=source.legacy_trials()
    for ci,(old,row) in enumerate(zip(prior,report['rows'],strict=True)):
        expected={k:old[k] for k in ['case_id','w','b','mean','first_hessian']}
        expected.update(parent_status=old['status'],status=old['status'],searched=ci in target_set,trial_offset=ti*300 if ci in target_set else None,
            best_pair_index=None,family_min_energy_interval=None,symmetric_min_energy_interval=None,asymmetric_min_energy_interval=None,new_exclusion_reason='NONE')
        w,b,m=map(Q,(old['w'],old['b'],old['mean']));assert Q(old['first_hessian'])==1/(m*(1-m))-2*w+b
        if ci not in target_set:assert row==expected;counts['retained_source_states']+=1;continue
        assert old['status']=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED' and Q(old['first_hessian'])>0
        selected=trials[ti*300:(ti+1)*300];ti+=1
        for i,(pair,r) in enumerate(zip(pairs,selected,strict=True)):
            assert r['case_index']==ci and r['pair_index']==i;l,h=Q(pair['l']),Q(pair['h']);d=h-l
            if not l<m<h:
                assert r=={'case_index':ci,'pair_index':i,'status':'INELIGIBLE_INVENTORY'};counts['inventory_refusals']+=1
            else:
                assert set(r)=={'case_index','pair_index','status','width_cap','width','minimum_term_method','root_product_interval','family_min_energy_interval'}
                fraction=(m-l)/d;cap=2*min(fraction,1-fraction);tau=Q(r['width']);assert r['width_cap']==str(cap) and 0<tau<=cap
                L=1-fraction-tau/2;R=fraction-tau/2;assert min(L,R)>=0 and L+tau+R==1 and L*l+tau*(l+h)/2+R*h==m;counts['inventory_identities']+=1
                fl0,fl1=map(Q,co['potentials'][old['w']+':'+str(l)]);fh0,fh1=map(Q,co['potentials'][old['w']+':'+str(h)]);fm0,fm1=map(Q,co['potentials'][old['w']+':'+str(m)])
                c0=(1-fraction)*fl0+fraction*fh0-fm1;c1=(1-fraction)*fl1+fraction*fh1-fm0
                a0,a1=map(Q,co['pair_integrals'][old['w']+':'+str(i)]['ramp_excess_interval']);g0,g1=map(Q,co['gradients'][old['b']+':'+str(i)])
                if a0<=0 or g0>=a0*cap*cap:
                    assert r['minimum_term_method']=='AT_CAP' and r['root_product_interval'] is None;lower=c0+a0*cap+g0/cap;counts['cap_supports']+=1
                else:
                    assert r['minimum_term_method']=='INTERIOR';lo,hi=map(Q,r['root_product_interval']);q=a0*g0
                    assert 0<=lo<=hi and lo*lo<=q<=hi*hi and hi-lo in [Q(0),Q(1,2**80)] and (lo*2**80).denominator==(hi*2**80).denominator==1
                    lower=c0+2*lo;counts['interior_supports']+=1
                upper=c1+a1*tau+g1/tau;assert r['family_min_energy_interval']==[str(lower),str(upper)] and 0<=upper-lower<Q(1,10**16)
                status='LOWER_ENERGY' if upper<0 else 'NONLOWER_WITHIN_FAMILY' if lower>=0 else 'NUMERICALLY_UNRESOLVED';assert r['status']==status
                x0,x1=potential(w,l);y0,y1=potential(w,h);z0,z1=potential(w,m);e0,e1=excess(w,l,h)
                actual_upper=(1-fraction)*x1+fraction*y1-z0+e1*tau+b*d*d/(2*pi0*pi0*tau)
                assert actual_upper<=upper;counts['admissible_upper_witnesses']+=1
            if pair['legacy_symmetric']:
                old_trial=legacy[8*ci+source.LEGACY.index(l)]
                assert (old_trial['status']=='INELIGIBLE_INVENTORY')==(r['status']=='INELIGIBLE_INVENTORY')
                if 'family_min_energy_interval' in r:
                    a,bound=map(Q,r['family_min_energy_interval']);c,e=map(Q,old_trial['family_min_energy_interval'])
                    assert max(a,c)<=min(bound,e) and a>=0
                counts['legacy_symmetric_rechecks']+=1
        good=[r for r in selected if r['status']!='INELIGIBLE_INVENTORY'];best=min(good,key=lambda r:(Q(r['family_min_energy_interval'][1]),r['pair_index']))
        all_min=minimum_interval(selected);sym=minimum_interval([r for r in selected if pairs[r['pair_index']]['symmetric']]);asym=minimum_interval([r for r in selected if not pairs[r['pair_index']]['symmetric']])
        reason='NONE'
        if all_min[1]<0:
            expected['status']='UNIFORM_STRICT_LOCAL_NOT_GLOBAL';reason='SYMMETRIC_GRID_WITNESS' if sym[1]<0 else 'ASYMMETRIC_WITNESS_SYMMETRIC_GRID_NONLOWER' if sym[0]>=0 else 'ASYMMETRIC_WITNESS_SYMMETRIC_UNRESOLVED'
        expected.update(best_pair_index=best['pair_index'],family_min_energy_interval=list(map(str,all_min)),symmetric_min_energy_interval=list(map(str,sym)),asymmetric_min_energy_interval=list(map(str,asym)),new_exclusion_reason=reason)
        assert row==expected;counts['searched_state_classifications']+=1
    assert ti==94
    summary={'source_states':1470,'searched_states':94,'retained_states':1376,'endpoint_knots':25,'endpoint_pairs':300,'symmetric_pairs':12,'asymmetric_pairs':288,'trial_slots':28200,
        'trial_statuses':dict(Counter(r['status'] for r in trials)),'state_statuses':dict(Counter(r['status'] for r in report['rows'])),
        'new_exclusion_reasons':dict(Counter(r['new_exclusion_reason'] for r in report['rows'] if r['searched'])),
        'new_uniform_exclusions':sum(r['searched'] and r['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL' for r in report['rows']),
        'potential_cards':len(co['potentials']),'pair_integral_cards':len(co['pair_integrals']),'gradient_cards':len(co['gradients'])}
    assert report['counts']==summary and record.digest(record.encoded(trials))==report['trial_payload_sha256'] and len(record.encoded(trials))==report['trial_payload_bytes']
    independent_process();return summary
