"""Necessary all-point cap bounds and uniform slow-mode constructions."""
from collections import Counter
from fractions import Fraction as Q
import record
import sources
def outer(values,ranges,budget):
    if budget<0 or len(values)!=len(ranges) or len(values)<2: raise ValueError('bound inputs')
    lower=None; active=None; selected=None
    for i,(y,(lo,hi)) in enumerate(zip(values,ranges,strict=True)):
        if i==0: continue
        if not 0<=lo<=hi<1: raise ValueError('positive-time cap coefficient')
        candidate=min((y-budget-r*(values[0]+budget))/(1-r) for r in [lo,hi])
        if lower is None or candidate>lower: lower,active,selected=candidate,i,[lo,hi]
    upper=min(y+budget for y in values); right=next(i for i,y in enumerate(values) if y+budget==upper)
    return lower,upper,active,right,selected
def slow(intercept,upper,budget,horizon,amplitude,minimum_tau=Q(128)):
    slack=budget-upper
    if slack<=0 or horizon<=0 or amplitude<=0 or minimum_tau<=0: raise ValueError('strict slack/positive family inputs')
    delta=slack/2; tau=max(minimum_tau,amplitude*horizon/delta); departure=amplitude*horizon/tau
    return {'added_amplitude_V':amplitude,'added_tau_h':tau,'certified_slack_V':slack,'allocated_departure_V':delta,
        'uniform_departure_upper_V':departure,'new_uniform_error_upper_V':upper+departure,'initial_difference_V':Q(0),
        'old_oriented_intercept_V':intercept,'new_oriented_intercept_V':intercept-amplitude,'intercept_shift_oriented_V':-amplitude}
def execute(pin,p):
    old,inp,grids=record.parent(); cfg=record.load(record.HERE/'inputs.json'); traces=sources.primary(); fs={f['fit_id']:f for f in old['fits']}
    eps=Q(1,2**42); scale=2**44; caps=list(map(Q,cfg['maximum_time_constants_h'])); taus=list(map(Q,inp['all_time_constants_h']))
    metadata=[]; cards=[]; roles=[]; families=[]; point_checks=0
    for trace in traces:
        metadata.append({k:v for k,v in trace.items() if k not in ['times','voltages']}); sign=1 if trace['conditioning']=='charge' else -1
        for w in inp['windows']:
            first=w['first_source_index']; t=trace['times'][first:]; relative=[u-t[0] for u in t]; y=[sign*v for v in trace['voltages'][first:]]
            gid=record.digest(relative); grid=grids[gid]['rows']; T=relative[-1]; window_fits=[fs[trace['id']+':'+w['id']+':'+d['id']] for d in inp['dictionaries']]
            for b in cfg['uniform_error_budgets_V']:
                B=Q(b); shape=Q(window_fits[0]['accepted_shape_lower_V'])
                for cap,j in zip(caps,cfg['parent_basis_indices'],strict=True):
                    if taus[j]!=cap: raise ValueError('cap basis identity')
                    rr=[(max(Q(0),Q(row[j],scale)-eps),min(Q(1),Q(row[j],scale)+eps)) for row in grid]; rr[0]=(Q(1),Q(1))
                    lo,hi,left,right,active=outer(y,rr,B); witnesses=[]
                    for f in window_fits:
                        indices=next(d['indices'] for d in inp['dictionaries'] if d['id']==f['dictionary_id']); amps=list(map(Q,f['amplitudes_V']))
                        largest=max([taus[k] for k,a in zip(indices,amps,strict=True) if a]+[Q(0)])
                        U=Q(f['minimum_uniform_error_bounds_V'][1]); L=Q(f['anchor_last_oriented_V'])+Q(f['offset_relative_to_last_oriented_V'])
                        if U<=B and largest<=cap:
                            if not lo<=L<=hi: raise ValueError('parent witness outside necessary interval')
                            witnesses.append({'fit_id':f['fit_id'],'maximum_active_tau_h':largest,'oriented_intercept_V':L,'uniform_error_upper_V':U})
                    empty=lo>hi; shape_refuted=shape>B
                    if (empty or shape_refuted) and witnesses: raise ValueError('refutation/witness contradiction')
                    status='REFUTED_BY_INTERCEPT_BOUND' if empty else 'REFUTED_BY_REUSED_SHAPE_BOUND' if shape_refuted else 'ADMITTED_BY_PARENT_WITNESS' if witnesses else 'NECESSARY_INTERVAL_ONLY'
                    end=rr[-1]; amplification=[(1+r)/(1-r) for r in end]
                    cards.append({'trace_id':trace['id'],'window_id':w['id'],'first_source_index':first,'last_source_index':1440,'samples':len(y),
                        'orientation':sign,'allowance_V':B,'maximum_tau_h':cap,'horizon_h':T,'oriented_intercept_outer_V':[lo,hi],
                        'physical_sign_intercept_outer_V':[lo,hi] if sign==1 else [-hi,-lo],
                        'lower_active_source_index':first+left,'upper_active_source_index':first+right,'lower_active_cap_coefficient_box':active,
                        'endpoint_box_amplification_enclosure':amplification,'intercept_bound_empty':empty,'reused_shape_lower_V':shape,
                        'reused_shape_refuted':shape_refuted,'new_cap_refusal_beyond_shape':empty and not shape_refuted,
                        'parent_witnesses':witnesses,'status':status,'sharp_feasible_set_computed':False})
                    point_checks+=len(y)-1
            for f in window_fits:
                U=Q(f['minimum_uniform_error_bounds_V'][1]); L=Q(f['anchor_last_oriented_V'])+Q(f['offset_relative_to_last_oriented_V'])
                for b in cfg['uniform_error_budgets_V']:
                    B=Q(b); parent_status=next(v['status'] for v in old['budget_screens'] if v['fit_id']==f['fit_id'] and Q(v['allowance_V'])==B)
                    status='UNCAPPED_INTERCEPT_UNBOUNDED_BELOW' if parent_status=='CATALOG_COMPATIBLE' and B>U else 'NO_CONSTRUCTION_AT_REGISTERED_BUDGET' if parent_status=='CATALOG_COMPATIBLE' else 'PARENT_CATALOGUE_NOT_ADMITTED'
                    role={'fit_id':f['fit_id'],'trace_id':trace['id'],'window_id':w['id'],'orientation':sign,'allowance_V':B,'parent_catalogue_status':parent_status,
                        'parent_uniform_error_upper_V':U,'parent_oriented_intercept_V':L,'certified_slack_V':B-U,'status':status,'exact_data_alias_claimed':False}
                    roles.append(role)
                    if status=='UNCAPPED_INTERCEPT_UNBOUNDED_BELOW':
                        for a in cfg['source_bound_asymptote_shifts_V']:
                            v=slow(L,U,B,T,Q(a),Q(cfg['minimum_new_mode_tau_h'])); families.append({'fit_id':f['fit_id'],'allowance_V':B,'horizon_h':T,'orientation':sign,
                                **v,'new_physical_sign_intercept_V':sign*v['new_oriented_intercept_V'],'cap_removed':True,'source_fit_within_registered_budget':True,'equilibrium_claimed':False})
    counts={'source_traces':len(traces),'unique_source_samples':sum(len(t['times']) for t in traces),'source_windows':54,'class_cards':len(cards),
        'class_statuses':dict(Counter(c['status'] for c in cards)),'new_cap_refusals_beyond_shape':sum(c['new_cap_refusal_beyond_shape'] for c in cards),
        'parent_roles':len(roles),'parent_role_statuses':dict(Counter(c['status'] for c in roles)),'source_bound_family_examples':len(families),'all_point_cap_inequalities':point_checks}
    if (len(traces),counts['unique_source_samples'],len(cards),len(roles))!=(18,25938,648,324): raise ValueError('complete matrix cardinality')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_study_sha256':record.PINS['results/study.json'],'parent_audit_sha256':record.PINS['results/audit.json'],
        'counts':counts,'source_traces':metadata,'class_cards':cards,'parent_roles':roles,'family_examples':families,'unit_roles':p['unit_roles'],'limits':p['limits'],
        'parent_primal_dual_proofs_reused_not_recomputed':True,'new_measurements':0,'new_source_bodies':0,'unbounded_family_requires_strict_slack':True,
        'equilibrium_voltage_identified':False,'physical_RC_parameters_identified':False,'physical_validation':False,'prospective_validation':False,
        'energy_or_pack_performance_established':False,'operating_authority':'none'}
