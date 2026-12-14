"""Independent true-exponential and sparse primal/dual certificate checking."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
import json
import sys
import record
import sources
def need(value,message):
    if not value: raise ValueError(message)

@lru_cache(maxsize=65536)
def exp_bounds(x):
    """Exact alternating series, followed by directed dyadic squaring."""
    x=Q(x); need(x>=0,'nonnegative exponential argument')
    if x==0: return Q(1),Q(1)
    if x>=64: return Q(0),Q(1,2**64)
    k=0; u=x
    while u>Q(1,8): u/=2; k+=1
    term=Q(1); upper=term
    for j in range(1,21): term*=-u/j; upper+=term
    lower=upper-term*u/21
    scale=2**96
    def down(v): return Q((v*scale).numerator//(v*scale).denominator,scale)
    def up(v): return -down(-v)
    low,high=down(lower),up(upper)
    for _ in range(k): low,high=down(low*low),up(high*high)
    return max(Q(0),low),min(Q(1),high)

def weights(items,n):
    need(isinstance(items,list),'dual list')
    out={}
    for i,value in items:
        need(type(i) is int and 0<=i<n and i not in out,'unique in-range dual point')
        out[i]=Q(value); need(out[i]!=0,'no zero sparse weights')
    need(list(out)==sorted(out),'sorted sparse weights')
    return out

def certificate(fit,matrix,times,values,shape_lower,p,counts):
    n=len(times); k=len(matrix[0]); S=2**p['basis_bits']; eps=Q(p['coefficient_absolute_error_bound']); gamma=Q(p['dual_mixing_fraction'])
    amps=list(map(Q,fit['amplitudes_V'])); offset=Q(fit['offset_relative_to_last_oriented_V']); anchor=Q(fit['anchor_last_oriented_V'])
    need(len(amps)==k and min(amps)>=0 and anchor==values[-1],'positive amplitude/anchor certificate')
    need(all((a*1000*2**40).denominator==1 for a in amps) and (offset*1000*2**40).denominator==1,'declared primal rounding grid')
    allowance=eps*sum(amps); maximum=Q(0); predictions=[]
    for i,(time,y) in enumerate(zip(times,values,strict=True)):
        prediction=anchor+offset+sum(Q(v,S)*a for v,a in zip(matrix[i],amps,strict=True))
        maximum=max(maximum,abs(prediction-y)); predictions.append([time,prediction-allowance,prediction+allowance])
    upper=maximum+allowance
    need(record.digest(predictions)==fit['prediction_enclosure_sha256'],'all prediction enclosure bytes')
    need(Q(fit['grid_primal_error_V'])==maximum and Q(fit['coefficient_transfer_allowance_V'])==allowance,'full-point primal bound')
    grid=weights(fit['grid_dual_weights'],n); norm=sum(map(abs,grid.values()))
    need(sum(grid.values())==0 and norm<=1,'grid dual normalization')
    need(all(sum(v*Q(matrix[i][j],S) for i,v in grid.items())<=0 for j in range(k)),'all grid dual mode moments')
    if fit['dual_seed_status']=='EXACT_GRID_DUAL': need(fit['dual_fallback_reason'] is None,'exact dual reason')
    else: need(fit['dual_seed_status']=='SHAPE_LOWER_FALLBACK' and not grid and isinstance(fit['dual_fallback_reason'],str) and fit['dual_fallback_reason'],'explicit dual fallback')
    expected={i:(1-gamma)*v for i,v in grid.items()}; expected[0]=expected.get(0,Q(0))-gamma/2; expected[n-1]=expected.get(n-1,Q(0))+gamma/2
    expected={i:v for i,v in expected.items() if v}; robust=weights(fit['robust_dual_weights'],n)
    need(robust==expected and sum(robust.values())==0,'mixed dual construction')
    norm=sum(map(abs,robust.values())); need(norm<=1,'robust dual total variation')
    moments=[sum(v*Q(matrix[i][j],S) for i,v in robust.items())+eps*norm for j in range(k)]
    need(all(v<=0 for v in moments) and fit['robust_dual_moment_upper_bounds']==record.pack(moments),'all true-exponential dual moments')
    dual=sum(v*values[i] for i,v in robust.items()); lower=max(Q(0),shape_lower,dual)
    need(Q(fit['robust_dual_objective_lower_V'])==dual and Q(fit['accepted_shape_lower_V'])==shape_lower,'objective and old shape lower')
    need(lower<=upper and fit['minimum_uniform_error_bounds_V']==record.pack([lower,upper]),'true finite-dictionary minimax bounds')
    need(Q(fit['gap_V'])==upper-lower,'gap value')
    status='RESOLVED_AT_REGISTERED_GAP' if upper-lower<=Q(p['maximum_optimum_gap_V']) else 'NUMERICAL_GAP_OPEN'
    need(fit['enclosure_status']==status,'gap disposition')
    need(type(fit['seed_pivots']) is int and 0<=fit['seed_pivots']<=2000,'seed budget')
    need(fit['primal_origin'] in ['LP_SEED_ROUNDED','EMBEDDED_COARSE_PRIMAL'],'primal selection label')
    counts.update({'true_exponential_primal_sample_bounds':n,'robust_dual_mode_inequalities':k,'primal_dual_enclosures':1})
    return lower,upper

def verify(report,pin,study_sha,supplied_basis=None):
    p=record.checked(pin); inp=record.load(record.HERE/'inputs.json')
    need(not any(name in sys.modules for name in ['model','simplex','study']),'new optimizer imported by audit')
    old=sources.shape(); shapes={f['fit_id']:f for f in old['window_fits']}; parser=sources.secondary(); traces=parser.source()
    need(report['version']==record.VERSION and report['status']=='PASS' and report['freeze_sha256']==pin,'report header')
    need(report['parent_shape_study_sha256']==sources.PINS['results/study.json'] and report['parent_shape_audit_sha256']==sources.PINS['results/audit.json'],'parent outcome identities')
    need(report['limits']==p['limits'] and report['unit_roles']==p['unit_roles'],'limits/units')
    need(report['new_measurements']==report['new_source_bodies']==0 and report['operating_authority']=='none','acquisition or authority claim')
    for key in ['unrestricted_positive_spectrum_exclusion','physical_RC_parameters_identified','equilibrium_voltage_identified','physical_validation','prospective_validation','energy_or_pack_performance_established']:
        need(report[key] is False,'unsupported claim:'+key)
    tape=record.read_basis(report['basis']) if supplied_basis is None else supplied_basis
    need(isinstance(tape,list) and len({g['relative_times_sha256'] for g in tape})==len(tape),'unique complete basis grids')
    grids={g['relative_times_sha256']:g for g in tape}; seen=set(); metadata=[]; counts=Counter(); screens=[]; cursor=0
    taus=list(map(Q,inp['all_time_constants_h'])); eps=Q(p['coefficient_absolute_error_bound']); S=2**p['basis_bits']
    for trace in traces:
        sign=1 if trace['conditioning']=='charge' else -1; metadata.append({k:v for k,v in trace.items() if k not in ['times','voltages']})
        for window in inp['windows']:
            first=window['first_source_index']; times=trace['times'][first:]; relative=[t-times[0] for t in times]; gid=record.digest(relative)
            need(gid in grids,'source window basis missing'); given=grids[gid]; matrix=given['rows']
            need(given['sample_count']==len(times)==len(matrix),'all basis rows present')
            if gid not in seen:
                for t,row in zip(relative,matrix,strict=True):
                    need(len(row)==len(taus) and all(type(v) is int and 0<=v<=S for v in row),'dyadic basis row')
                    for tau,v in zip(taus,row,strict=True):
                        lo,hi=exp_bounds(t/tau); need(Q(v,S)-eps<=lo<=hi<=Q(v,S)+eps,'true exponential coefficient enclosure')
                        counts['rational_true_exponential_coefficient_enclosures']+=1
                seen.add(gid)
            values=[sign*v for v in trace['voltages'][first:]]; oldfit=shapes[trace['id']+':'+window['id']]
            a,_,_=parser.primal_dual(oldfit,times,values); counts['old_shape_primal_dual_sample_checks']+=a
            old_lower=Q(oldfit['minimum_uniform_error_V']); previous=None
            for dictionary in inp['dictionaries']:
                need(cursor<len(report['fits']),'complete fit matrix'); fit=report['fits'][cursor]; cursor+=1
                fid=trace['id']+':'+window['id']+':'+dictionary['id']; indices=dictionary['indices']; selected=[[row[j] for j in indices] for row in matrix]
                wanted={'fit_id':fid,'trace_id':trace['id'],'window_id':window['id'],'dictionary_id':dictionary['id'],
                    'first_source_index':first,'last_source_index':1440,'samples_checked':len(times),'orientation':sign,'basis_id':gid}
                need(all(fit[k]==v for k,v in wanted.items()),'full source/window/dictionary identity')
                lower,upper=certificate(fit,selected,times,values,old_lower,p,counts)
                if previous is not None:
                    coarse,ci=previous; need(upper<=Q(coarse['minimum_uniform_error_bounds_V'][1]),'nested upper must retain coarse witness')
                    if fit['primal_origin']=='EMBEDDED_COARSE_PRIMAL':
                        expected=[coarse['amplitudes_V'][ci.index(j)] if j in ci else '0' for j in indices]
                        need(fit['amplitudes_V']==expected and fit['offset_relative_to_last_oriented_V']==coarse['offset_relative_to_last_oriented_V'],'embedded coarse witness')
                else: need(fit['primal_origin']=='LP_SEED_ROUNDED','coarse primal origin')
                for budget in inp['uniform_error_budgets_V']:
                    e=Q(budget); screens.append({'fit_id':fid,'allowance_V':e,'status':'CATALOG_COMPATIBLE' if upper<=e else 'CATALOG_REFUTED' if lower>e else 'UNRESOLVED'})
                previous=fit,indices
    need(cursor==len(report['fits'])==108 and seen==set(grids),'no omitted/extra fits or grids')
    need(tape==[grids[g] for g in sorted(grids)],'canonical grid order')
    raw=record.encoded(tape); need(len(raw)==report['basis']['canonical_bytes'] and record.digest(tape)==report['basis']['canonical_sha256'],'whole basis identity')
    expected={'source_files':4,'source_acquired_blobs':7,'source_traces':len(traces),'unique_source_voltage_samples':sum(len(t['times']) for t in traces),
        'source_windows':54,'catalogue_fits':108,'budget_screens':len(screens),'source_window_sample_roles':40014,
        'catalogue_sample_checks':counts['true_exponential_primal_sample_bounds'],'basis_grids':len(grids),
        'unique_basis_coefficients':counts['rational_true_exponential_coefficient_enclosures'],
        'gap_statuses':dict(Counter(v['enclosure_status'] for v in report['fits'])),'dual_seed_statuses':dict(Counter(v['dual_seed_status'] for v in report['fits'])),
        'budget_statuses':dict(Counter(v['status'] for v in screens))}
    need(report['counts']==expected and report['source_traces']==record.pack(metadata) and report['budget_screens']==record.pack(screens),'complete matrix/count/source/decision readback')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'summary':expected,
        'independent_counts':dict(counts),'independent_raw_decimal_voltage_samples':25938,'old_shape_certificates_rechecked':54,
        'new_primary_optimizer_imported':False,'shared_pinned_source_parsers_Fraction_written_duality_and_serialization':True,
        'formal_proof_checker':False,'physical_validation':False}

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['capture','replay']); parser.add_argument('--freeze-sha256',required=True); parser.add_argument('--study-sha256',required=True); parser.add_argument('--audit-sha256'); a=parser.parse_args()
    need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study identity')
    if a.mode=='capture': record.write(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    value=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256,a.study_sha256); path=record.HERE/'results/audit.json'
    if a.mode=='capture': record.write(path,value)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(value): raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'independent_counts':value['independent_counts'],'summary':value['summary']},sort_keys=True))
