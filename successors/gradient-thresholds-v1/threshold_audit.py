"""Separate quadratic upper duals,lower width witnesses and all-field boundary readback."""
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys
import threshold_records as record
import threshold_inputs as source

sys.path.insert(0,str(record.PARENT))
record.module('endpoint_records',record.PARENT/'endpoint_records.py')
old=record.module('_threshold_old_audit',record.PARENT/'endpoint_audit.py')

def independent_process():
    forbidden={record.HERE/'threshold_math.py',record.HERE/'study.py'}
    for module in list(sys.modules.values()):
        p=getattr(module,'__file__',None)
        if p and Path(p).resolve() in forbidden:raise AssertionError('new primary imported')
    old.independent_process()

def kappa(m):
    if m==Q(1,2):return Q(4),Q(4)
    lo,hi=old.logarithm.log_interval((1-m)/m);scale=2/(1-2*m)
    return (scale*lo,scale*hi) if scale>0 else (scale*hi,scale*lo)

def quadratic_dual(c0,a0,g0,upper,cap,counts):
    def polynomial(x):return upper*g0+c0*x+a0*x*x
    points=[Q(0),cap]
    if a0>0:
        x=-c0/(2*a0)
        if 0<x<cap:points.append(x);counts['interior_upper_dual_points']+=1
    assert min(polynomial(x) for x in points)>=0;counts['whole_width_upper_duals']+=1

def verify_card(card,C,A,g,cap,counts):
    c0,c1=C;a0,a1=A;g0,g1=g;lo,hi=map(Q,card['critical_b_interval']);assert 0<=lo<=hi
    quadratic_dual(c0,a0,g0,hi,cap,counts)
    width=card['witness_width'];method=card['witness_method']
    if width is None:assert lo==0 and method=='ZERO'
    else:
        t=Q(width);assert 0<t<=cap and lo*g1<=-c1*t-a1*t*t
        if method=='AT_CAP':assert t==cap
        else:assert method=='INTERIOR_VERTEX' and a1>0 and t==-c1/(2*a1) and t<cap
        counts['actual_width_lower_witnesses']+=1
    assert card['threshold_status']==('NO_POSITIVE_THRESHOLD' if hi==0 else 'POSITIVE_THRESHOLD' if lo>0 else 'SIGN_UNRESOLVED')

def verify(report,profiles,p,pin,counts):
    independent_process();prior,ws,means,pairs=source.cohort();views=[('w'+str(i)+':x'+str(j),w,m) for i,w in enumerate(ws) for j,m in enumerate(means)]
    assert report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin and report['limits']==p['limits']
    assert report['source_binding_sha256']==record.sha(record.HERE/'source-binding.json') and report['new_source_states']==report['new_measurements']==0 and report['operating_authority']=='none'
    for key in ['physical_validation','full_phase_map_solved','continuous_endpoint_optimization_claimed','stationary_trial_profiles_claimed']:assert report[key] is False
    assert report['pairs']==pairs and len(profiles)==44100 and len(report['views'])==147 and len(report['source_rows'])==1470
    co=report['coefficients'];knots=sorted({Q(pair[k]) for pair in pairs for k in ['l','h']});assert len(knots)==25
    assert set(co)=={'potentials','pair_integrals','gradient_per_b','kappas'}
    assert set(co['potentials'])=={w+':'+str(x) for w in ws for x in knots}
    assert set(co['pair_integrals'])=={w+':'+str(i) for w in ws for i in range(300)} and set(co['gradient_per_b'])=={str(i) for i in range(300)} and set(co['kappas'])==set(means)
    for m in means:old.enclosed(co['kappas'][m],kappa(Q(m)));counts['kappa_cards']+=1
    for w in ws:
        for x in knots:old.enclosed(co['potentials'][w+':'+str(x)],old.potential(Q(w),x));counts['potential_cards']+=1
        for i,pair in enumerate(pairs):
            l,h=Q(pair['l']),Q(pair['h']);a0,a1=old.excess(Q(w),l,h);l0,l1=old.potential(Q(w),l);h0,h1=old.potential(Q(w),h);card=co['pair_integrals'][w+':'+str(i)]
            assert set(card)=={'ramp_excess_interval','ramp_mean_potential_interval'}
            old.enclosed(card['ramp_excess_interval'],(a0,a1));old.enclosed(card['ramp_mean_potential_interval'],((l0+h0)/2+a0,(l1+h1)/2+a1));counts['curvature_integral_cards']+=1
    pi0,pi1=old.pi_interval()
    for i,pair in enumerate(pairs):
        d=Q(pair['h'])-Q(pair['l']);old.enclosed(co['gradient_per_b'][str(i)],(d*d/(2*pi1*pi1),d*d/(2*pi0*pi0)));counts['gradient_cards']+=1
    for vi,((vid,w,m),row) in enumerate(zip(views,report['views'],strict=True)):
        assert [row[k] for k in ['view_id','w','mean']]==[vid,w,m];x=Q(m);interaction=Q(w);selected=profiles[300*vi:300*(vi+1)]
        for i,(pair,r) in enumerate(zip(pairs,selected,strict=True)):
            assert r['view_index']==vi and r['pair_index']==i;l,h=Q(pair['l']),Q(pair['h'])
            if not l<x<h:assert r=={'view_index':vi,'pair_index':i,'status':'INELIGIBLE_INVENTORY'};counts['inventory_refusals']+=1;continue
            assert r['status']=='ELIGIBLE';fraction=(x-l)/(h-l);cap=2*min(fraction,1-fraction);assert r['width_cap']==str(cap)
            f0,f1=map(Q,co['potentials'][w+':'+str(l)]);h0,h1=map(Q,co['potentials'][w+':'+str(h)]);u0,u1=map(Q,co['potentials'][w+':'+m])
            C=((1-fraction)*f0+fraction*h0-u1,(1-fraction)*f1+fraction*h1-u0);A=tuple(map(Q,co['pair_integrals'][w+':'+str(i)]['ramp_excess_interval']));g=tuple(map(Q,co['gradient_per_b'][str(i)]))
            assert Q(r['critical_b_interval'][1])-Q(r['critical_b_interval'][0])<Q(p['threshold_tolerance']);verify_card(r,C,A,g,cap,counts)
            if r['witness_width'] is not None:
                t=Q(r['witness_width']);L=1-fraction-t/2;R=fraction-t/2;assert min(L,R)>=0 and L+t+R==1 and L*l+t*(l+h)/2+R*h==x;counts['inventory_identities']+=1
        good=[r for r in selected if r['status']=='ELIGIBLE'];lower=max(Q(r['critical_b_interval'][0]) for r in good);upper=max(Q(r['critical_b_interval'][1]) for r in good)
        best=max(good,key=lambda r:(Q(r['critical_b_interval'][0]),-r['pair_index'])) if lower>0 else None
        linear=2*interaction-1/(x*(1-x));k0,k1=map(Q,co['kappas'][m]);sufficient=(2*interaction-k1,2*interaction-k0);floor=max(Q(0),linear)
        gl,gh=max(Q(0),linear,lower),max(Q(0),sufficient[1]);assert gl<=gh
        band='BAND_CERTIFIED' if lower>floor else 'NO_BAND_IN_CATALOG' if upper<=floor else 'BAND_BOUNDARY_UNRESOLVED'
        exact='EXACT_ZERO' if gh==0 else 'EXACT_POSITIVE' if gl==gh else 'ENCLOSED_NOT_EXACT'
        expected={'view_id':vid,'w':w,'mean':m,'linear_instability_boundary':str(linear),'kappa_interval':list(map(str,(k0,k1))),
            'uniform_global_sufficient_boundary_interval':list(map(str,sufficient)),'catalog_critical_b_interval':list(map(str,(lower,upper))),
            'critical_pair_index':None if best is None else best['pair_index'],'witness_width':None if best is None else best['witness_width'],
            'local_stability_b_floor':str(floor),'metastable_band_status':band,'metastable_open_band':list(map(str,(floor,lower))) if band=='BAND_CERTIFIED' else None,
            'all_field_critical_b_interval':list(map(str,(gl,gh))),'all_field_critical_status':exact}
        assert row==expected;counts['parameter_views']+=1
    lookup={(r['w'],r['mean']):r for r in report['views']}
    for oldrow,r in zip(prior,report['source_rows'],strict=True):
        v=lookup[oldrow['w'],oldrow['mean']];b=Q(oldrow['b']);lin=Q(v['linear_instability_boundary']);glob=Q(v['all_field_critical_b_interval'][1]);trial=Q(v['catalog_critical_b_interval'][0])
        status='UNIFORM_UNIQUE_GLOBAL_MINIMUM' if b>=glob else 'UNIFORM_UNSTABLE_NOT_GLOBAL' if b<lin else 'UNIFORM_STRICT_LOCAL_NOT_GLOBAL' if b<trial else 'UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED' if b>lin else 'UNIFORM_MARGINAL_GLOBAL_UNRESOLVED'
        assert status==oldrow['status'] and r=={k:oldrow[k] for k in ['case_id','w','b','mean','first_hessian','status']};counts['source_dispositions_rechecked']+=1
    eligible=[r for r in profiles if r['status']=='ELIGIBLE']
    summary={'source_states':1470,'parameter_views':147,'endpoint_pairs':300,'profile_slots':44100,'profile_statuses':dict(Counter(r['status'] for r in profiles)),
        'threshold_statuses':dict(Counter(r['threshold_status'] for r in eligible)),'band_statuses':dict(Counter(v['metastable_band_status'] for v in report['views'])),
        'all_field_critical_statuses':dict(Counter(v['all_field_critical_status'] for v in report['views'])),
        'source_state_statuses':dict(Counter(r['status'] for r in report['source_rows'])),'potential_cards':175,'pair_integral_cards':2100,'gradient_cards':300,'kappa_cards':21}
    assert report['counts']==summary and record.digest(record.encoded(profiles))==report['profile_payload_sha256'] and len(record.encoded(profiles))==report['profile_payload_bytes']
    independent_process();return summary
