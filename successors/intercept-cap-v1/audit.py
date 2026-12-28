"""Separate rational coefficient and derivative-directed cap/slack reconstruction."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
import json
import sys
import record
import sources
def need(x,message):
    if not x: raise ValueError(message)
@lru_cache(maxsize=16384)
def exp_box(x):
    x=Q(x); need(x>=0,'nonnegative exponential argument')
    if x==0: return Q(1),Q(1)
    u=x; k=0
    while u>Q(1,16): u/=2; k+=1
    term=Q(1); upper=Q(1)
    for j in range(1,29): term*=-u/j; upper+=term
    lower=upper-term*u/29; scale=2**88
    def down(v): z=v*scale; return Q(z.numerator//z.denominator,scale)
    def up(v): return -down(-v)
    lo,hi=down(lower),up(upper)
    for _ in range(k): lo,hi=down(lo*lo),up(hi*hi)
    return max(Q(0),lo),min(Q(1),hi)
def bound(values,boxes,B):
    lower=None; active=None; rbox=None
    for i in range(1,len(values)):
        lo,hi=boxes[i]; need(0<=lo<=hi<1,'positive-time coefficient box')
        difference=values[0]-values[i]+2*B; r=hi if difference>=0 else lo
        candidate=values[i]-B-difference*r/(1-r)
        if lower is None or candidate>lower: lower,active,rbox=candidate,i,[lo,hi]
    right=min(range(len(values)),key=lambda i:values[i]); return lower,values[right]+B,active,right,rbox
def reconstruct(pin,p):
    old,inp,grids=record.parent(); cfg=record.load(record.HERE/'inputs.json'); traces=sources.secondary(); lookup={f['fit_id']:f for f in old['fits']}
    scales=2**44; eps=Q(1,2**42); caps=list(map(Q,cfg['maximum_time_constants_h'])); taus=list(map(Q,inp['all_time_constants_h']))
    need(cfg['slack_fraction']=='1/2' and Q(cfg['minimum_new_mode_tau_h'])>max(taus),'registered slow-mode support')
    checked=set(); coefficients=0; cards=[]; roles=[]; families=[]; metadata=[]; inequalities=0
    for trace in traces:
        metadata.append({k:v for k,v in trace.items() if k not in ['times','voltages']}); sign={'charge':1,'discharge':-1}[trace['conditioning']]
        for w in inp['windows']:
            first=w['first_source_index']; absolute=trace['times'][first:]; relative=[v-absolute[0] for v in absolute]; y=[sign*v for v in trace['voltages'][first:]]; T=relative[-1]
            gid=record.digest(relative); grid=grids[gid]['rows']; need(len(grid)==len(y)==grids[gid]['sample_count'],'complete source/basis rows')
            if gid not in checked:
                for t,row in zip(relative,grid,strict=True):
                    for cap,j in zip(caps,cfg['parent_basis_indices'],strict=True):
                        need(taus[j]==cap and type(row[j]) is int,'cap column identity')
                        lo,hi=exp_box(t/cap); z=Q(row[j],scales); need(z-eps<=lo<=hi<=z+eps,'independent true cap coefficient')
                        coefficients+=1
                checked.add(gid)
            ff=[lookup[trace['id']+':'+w['id']+':'+d['id']] for d in inp['dictionaries']]
            need(ff[0]['accepted_shape_lower_V']==ff[1]['accepted_shape_lower_V'],'shared old shape lower')
            for b in cfg['uniform_error_budgets_V']:
                B=Q(b); shape=Q(ff[0]['accepted_shape_lower_V'])
                for cap,j in zip(caps,cfg['parent_basis_indices'],strict=True):
                    boxes=[(max(Q(0),Q(row[j],scales)-eps),min(Q(1),Q(row[j],scales)+eps)) for row in grid]; boxes[0]=(Q(1),Q(1))
                    lo,hi,left,right,active=bound(y,boxes,B); witnesses=[]
                    for f in ff:
                        dictionary=next(d for d in inp['dictionaries'] if d['id']==f['dictionary_id'])
                        pairs=list(zip(dictionary['indices'],map(Q,f['amplitudes_V']),strict=True)); need(all(a>=0 for _,a in pairs),'parent positive amplitudes')
                        active_taus=[taus[j] for j,a in pairs if a>0]; largest=max(active_taus) if active_taus else Q(0)
                        U=Q(f['minimum_uniform_error_bounds_V'][1]); L=sum(map(Q,[f['anchor_last_oriented_V'],f['offset_relative_to_last_oriented_V']]))
                        if largest<=cap and U<=B:
                            need(lo<=L<=hi,'witness/cap interval containment')
                            witnesses.append({'fit_id':f['fit_id'],'maximum_active_tau_h':largest,'oriented_intercept_V':L,'uniform_error_upper_V':U})
                    empty=lo>hi; shape_bad=shape>B; need(not witnesses or not(empty or shape_bad),'witness/refutation contradiction')
                    status='REFUTED_BY_INTERCEPT_BOUND' if empty else 'REFUTED_BY_REUSED_SHAPE_BOUND' if shape_bad else 'ADMITTED_BY_PARENT_WITNESS' if witnesses else 'NECESSARY_INTERVAL_ONLY'
                    endlo,endhi=boxes[-1]; amplification=[2/(1-endlo)-1,2/(1-endhi)-1]
                    cards.append({'trace_id':trace['id'],'window_id':w['id'],'first_source_index':first,'last_source_index':1440,'samples':len(y),
                        'orientation':sign,'allowance_V':B,'maximum_tau_h':cap,'horizon_h':T,'oriented_intercept_outer_V':[lo,hi],
                        'physical_sign_intercept_outer_V':[lo,hi] if sign==1 else [-hi,-lo],
                        'lower_active_source_index':first+left,'upper_active_source_index':first+right,'lower_active_cap_coefficient_box':active,
                        'endpoint_box_amplification_enclosure':amplification,'intercept_bound_empty':empty,'reused_shape_lower_V':shape,
                        'reused_shape_refuted':shape_bad,'new_cap_refusal_beyond_shape':empty and not shape_bad,
                        'parent_witnesses':witnesses,'status':status,'sharp_feasible_set_computed':False})
                    inequalities+=len(y)-1
            for f in ff:
                U=Q(f['minimum_uniform_error_bounds_V'][1]); L=Q(f['anchor_last_oriented_V'])+Q(f['offset_relative_to_last_oriented_V'])
                for b in cfg['uniform_error_budgets_V']:
                    B=Q(b); matched=[r for r in old['budget_screens'] if r['fit_id']==f['fit_id'] and Q(r['allowance_V'])==B]; need(len(matched)==1,'unique parent role')
                    parent_status=matched[0]['status']; slack=B-U
                    status='PARENT_CATALOGUE_NOT_ADMITTED' if parent_status!='CATALOG_COMPATIBLE' else 'NO_CONSTRUCTION_AT_REGISTERED_BUDGET' if slack<=0 else 'UNCAPPED_INTERCEPT_UNBOUNDED_BELOW'
                    roles.append({'fit_id':f['fit_id'],'trace_id':trace['id'],'window_id':w['id'],'orientation':sign,'allowance_V':B,'parent_catalogue_status':parent_status,
                        'parent_uniform_error_upper_V':U,'parent_oriented_intercept_V':L,'certified_slack_V':slack,'status':status,'exact_data_alias_claimed':False})
                    if status=='UNCAPPED_INTERCEPT_UNBOUNDED_BELOW':
                        for a in cfg['source_bound_asymptote_shifts_V']:
                            A=Q(a); delta=slack*Q(cfg['slack_fraction']); tau=max(Q(cfg['minimum_new_mode_tau_h']),A*T/delta); departure=T*A/tau
                            need(slack>0 and A>0 and tau>max(taus) and 0<departure<=delta and U+departure<=B,'whole-window source family inequalities')
                            families.append({'fit_id':f['fit_id'],'allowance_V':B,'horizon_h':T,'orientation':sign,
                                'added_amplitude_V':A,'added_tau_h':tau,'certified_slack_V':slack,'allocated_departure_V':delta,
                                'uniform_departure_upper_V':departure,'new_uniform_error_upper_V':U+departure,'initial_difference_V':Q(0),
                                'old_oriented_intercept_V':L,'new_oriented_intercept_V':L-A,'intercept_shift_oriented_V':-A,
                                'new_physical_sign_intercept_V':sign*(L-A),'cap_removed':True,'source_fit_within_registered_budget':True,'equilibrium_claimed':False})
    need(checked==set(grids),'all source basis grids checked')
    counts={'source_traces':len(traces),'unique_source_samples':sum(len(t['times']) for t in traces),'source_windows':54,'class_cards':len(cards),
        'class_statuses':dict(Counter(c['status'] for c in cards)),'new_cap_refusals_beyond_shape':sum(c['new_cap_refusal_beyond_shape'] for c in cards),
        'parent_roles':len(roles),'parent_role_statuses':dict(Counter(c['status'] for c in roles)),'source_bound_family_examples':len(families),'all_point_cap_inequalities':inequalities}
    result={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_study_sha256':record.PINS['results/study.json'],'parent_audit_sha256':record.PINS['results/audit.json'],
        'counts':counts,'source_traces':metadata,'class_cards':cards,'parent_roles':roles,'family_examples':families,'unit_roles':p['unit_roles'],'limits':p['limits'],
        'parent_primal_dual_proofs_reused_not_recomputed':True,'new_measurements':0,'new_source_bodies':0,'unbounded_family_requires_strict_slack':True,
        'equilibrium_voltage_identified':False,'physical_RC_parameters_identified':False,'physical_validation':False,'prospective_validation':False,
        'energy_or_pack_performance_established':False,'operating_authority':'none'}
    return result,coefficients
def verify(report,pin,study_sha):
    p=record.checked(pin); need('model' not in sys.modules and 'study' not in sys.modules,'new primary imported')
    expected,coefficients=reconstruct(pin,p); need(report==record.pack(expected),'complete cap/source/slack/family/claim report differs')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'summary':expected['counts'],
        'true_cap_coefficients_independently_enclosed':coefficients,'all_point_cap_inequalities_rebuilt':expected['counts']['all_point_cap_inequalities'],
        'new_primary_imported':False,'parent_primal_dual_proofs_reused_not_recomputed':True,'shared_Fraction_written_model_serialization_and_pinned_source_parsers':True,
        'formal_proof_checker':False,'physical_validation':False,'equilibrium_voltage_identified':False}
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['capture','replay']); parser.add_argument('--freeze-sha256',required=True); parser.add_argument('--study-sha256',required=True); parser.add_argument('--audit-sha256'); a=parser.parse_args()
    need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study identity')
    if a.mode=='capture': record.write(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256,a.study_sha256); path=record.HERE/'results/audit.json'
    if a.mode=='capture': record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj): raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'summary':obj['summary']},sort_keys=True))
