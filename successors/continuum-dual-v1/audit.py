"""Separate exponential arithmetic and exhaustive all-rate certificate checking."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import time
import record
import sources


def require(ok,reason):
    if not ok:raise ValueError(reason)


def outward(lo,hi,bits):
    s=1<<bits
    return F((lo*s).__floor__(),s),F((hi*s).__ceil__(),s)


@lru_cache(maxsize=131072)
def negative_exp(x):
    x=F(x);require(x>=0,'audit exponent domain')
    if not x:return F(1),F(1)
    if x>=80:return F(0),F(1,1<<80)
    y=x;n=0
    while y>F(1,4):y/=2;n+=1
    term=total=F(1)
    for k in range(1,49):term*=y/k;total+=term
    tail=term*y/49/(1-y/50)
    lo,hi=outward(1/(total+tail),1/total,128)
    for _ in range(n):lo,hi=outward(lo*lo,hi*hi,128)
    return max(F(0),lo),min(F(1),hi)


@lru_cache(maxsize=131072)
def basis(a,x):
    a=F(a);require(0<=a<=1,'audit normalized time')
    if not a:return F(1),F(1)
    if a==1 or x is None:return F(0),F(0)
    x=F(x)
    if not x:return 1-a,1-a
    ea,et=negative_exp(a*x),negative_exp(x)
    require(et[1]<1,'audit positive denominator')
    return outward(max(F(0),(ea[0]-et[1])/(1-et[0])),min(F(1),(ea[1]-et[0])/(1-et[1])),80)


def point(q,alpha,x):
    lo=hi=F(0)
    for i,w in q:
        a,b=basis(alpha[i],x);lo+=w*(a if w>=0 else b);hi+=w*(b if w>=0 else a)
    return lo,hi


def upper(q,alpha,a,b):
    result=F(0)
    for i,w in q:
        if w>0:result+=w*basis(alpha[i],a)[1]
        else:result+=w*basis(alpha[i],b)[0]
    return result


def verify(report,pin,study_pin):
    began=time.monotonic();p=record.checked(pin);parent=record.load(record.OWNER/p['parent_report'])
    require(report['status']=='PASS' and report['version']==record.VERSION and report['freeze_sha256']==pin,'header')
    require(report['parent_report_sha256']==record.sha(record.OWNER/p['parent_report']),'parent report')
    require(report['limits']==p['limits'] and report['unit_roles']==p['unit_roles'],'units/limits')
    require(len(report['proofs'])==108 and len(report['windows'])==54 and len(report['budget_screens'])==162,'matrix denominator')
    tape=record.read_covers(report['cover_binding'],p);require(len(tape)==108,'cover denominator')
    traces={r['id']:r for r in sources.secondary()};checks=0;endpoint_roles=0;refined=[]
    for old,r,cover in zip(parent['fits'],report['proofs'],tape,strict=True):
        require(r['fit_id']==old['fit_id']==cover['fit_id'],'seed identity')
        for key in ['trace_id','window_id','dictionary_id','first_source_index']:require(r[key]==old[key],'source role:'+key)
        trace=traces[old['trace_id']];start=old['first_source_index'];times=trace['times'][start:];T=times[-1]-times[0]
        alpha=[(t-times[0])/T for t in times];y=[old['orientation']*v for v in trace['voltages'][start:]]
        require(r['sample_count']==len(times) and F(r['window_duration_h'])==T and r['normalized_times_sha256']==record.digest(alpha),'exact window clock')
        require(r['canonical_time_voltage_sha256']==trace['canonical_time_voltage_sha256'],'canonical source')
        q=[[i,F(v)] for i,v in old['grid_dual_weights']]
        require(r['raw_dual_weights']==record.pack(q),'raw seed weights')
        require(sum(v for i,v in q)==0 and sum(abs(v) for i,v in q)<=1 and all(type(i) is int and 0<=i<len(y) for i,v in q),'dual normalization')
        points=[None if x is None else F(x) for x in cover['breakpoints_x']]
        require(points[0]==0 and points[-1] is None and all(x is not None for x in points[:-1]) and all(a<b for a,b in zip(points[:-2],points[1:-1])),'complete finite/infinite partition')
        require(len(points)-1==r['leaves'] and r['leaves']<=p['cover']['maximum_leaves_per_nonempty_seed'],'leaf cap/count')
        if q:
            n=p['cover']['subdivisions_per_octave']
            required={F(2)**k*(1+F(j,n)) for k in range(p['cover']['octave_first'],p['cover']['octave_last_exclusive']) for j in range(n)}|{F(0),F(2)**p['cover']['octave_last_exclusive']}
            require(required.issubset(set(points[:-1])),'initial full-rate cover endpoints')
        else:require(points==[0,None] and r['status']=='EXACT_EMPTY_DUAL','empty fallback certificate')
        B,lower,gap=map(F,[r['B_upper'],r['nonnegative_max_lower'],r['B_gap']]);require(0<=lower<=B and gap==B-lower,'repair range/gap')
        witness=r['lower_witness']
        if witness['kind']=='ZERO_FLOOR':require(lower==0 and witness['x'] is None,'nonnegative repair floor')
        else:
            require(witness['kind']=='POINT','witness type');x=None if witness['x'] is None else F(witness['x'])
            require(x in points and point(q,alpha,x)[0]>=lower,'repair lower witness')
        max_upper=F(0)
        for a,b in zip(points,points[1:]):
            u=upper(q,alpha,a,b);require(u<=B,'all-rate moment cover');max_upper=max(max_upper,u);checks+=1
        endpoint_roles+=len(points)*len(q)
        if q:
            expected_status='RESOLVED_REPAIR_GAP' if gap<=F(p['cover']['nonnegative_B_gap_target']) else 'COVER_GAP_OPEN_VALID_UPPER'
            require(r['status']==expected_status and (expected_status=='RESOLVED_REPAIR_GAP' or r['leaves']==1024),'stopping/gap boundary')
        weights={i:v for i,v in q};weights[0]=weights.get(0,F(0))-B;weights[len(y)-1]=weights.get(len(y)-1,F(0))+B
        repaired=[[i,v/(1+2*B)] for i,v in sorted(weights.items()) if v];norm=sum(abs(v) for i,v in repaired)
        require(r['repaired_dual_weights']==record.pack(repaired) and F(r['repaired_dual_L1norm'])==norm<=1 and sum(v for i,v in repaired)==0,'all-rate repaired dual')
        objective=sum(v*y[i] for i,v in repaired)
        require(F(r['all_rate_dual_objective_lower_V'])==objective and r['old_dictionary_error_lower_V']==old['minimum_uniform_error_bounds_V'][0],'global objective/old comparison')
        refined.append({'fit_id':r['fit_id'],'maximum_nonnegative_cell_upper':str(max_upper),'cover_cells_verified':r['leaves'],'B_upper':r['B_upper']})
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('audit wall budget')
    windows=[];screens=[]
    for i in range(0,108,2):
        ps=report['proofs'][i:i+2];olds=parent['fits'][i:i+2];shape=F(olds[0]['accepted_shape_lower_V']);require(shape==F(olds[1]['accepted_shape_lower_V']),'shape source join')
        lo=max(F(0),shape,*(F(r['all_rate_dual_objective_lower_V']) for r in ps));hi=min(F(r['minimum_uniform_error_bounds_V'][1]) for r in olds)
        require(lo<=hi,'whole-trace primal/dual consistency');fid=ps[0]['trace_id']+':'+ps[0]['window_id']
        windows.append({'window_fit_id':fid,'trace_id':ps[0]['trace_id'],'window_id':ps[0]['window_id'],'seed_ids':[r['fit_id'] for r in ps],
            'accepted_shape_lower_V':str(shape),'minimum_uniform_error_bounds_V':[str(lo),str(hi)],'gap_V':str(hi-lo),'lower_strictly_above_shape':lo>shape,
            'parent_full_point_primal_and_shape_certificates_reused':True,'global_minimax_optimum_claimed':False})
        for budget in p['uniform_error_budgets_V']:
            status='REFUTED_ALL_POSITIVE_RATES' if lo>F(budget) else 'POSITIVE_SPECTRUM_WITNESS' if hi<=F(budget) else 'UNRESOLVED_REALIZATION'
            screens.append({'window_fit_id':fid,'budget_V':budget,'status':status,'old_shape_refuted':shape>F(budget),'new_exclusion_beyond_shape':status=='REFUTED_ALL_POSITIVE_RATES' and shape<=F(budget)})
    require(report['windows']==windows and report['budget_screens']==screens,'whole-window bounds/budgets')
    counts={'source_traces':18,'unique_source_samples':sum(len(t['times']) for t in traces.values()),'windows':54,'seeds':108,
        'nonempty_raw_seeds':sum(bool(r['raw_dual_weights']) for r in report['proofs']),'empty_fallback_seeds':sum(not r['raw_dual_weights'] for r in report['proofs']),
        'continuous_rate_cover_leaves':checks,'repair_gap_statuses':dict(Counter(r['status'] for r in report['proofs'])),
        'lower_bounds_strictly_above_shape':sum(r['lower_strictly_above_shape'] for r in windows),'budget_screens':162,
        'screen_statuses':dict(Counter(r['status'] for r in screens)),'new_exclusions_beyond_shape':sum(r['new_exclusion_beyond_shape'] for r in screens)}
    require(report['counts']==counts and counts['unique_source_samples']==25938 and counts['nonempty_raw_seeds']==85 and counts['empty_fallback_seeds']==23,'summary reconstruction')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'study_sha256':study_pin,'counts':counts,'all_rate_cover_refinements':refined,
        'continuous_rate_cells_verified':checks,'sparse_endpoint_basis_roles':endpoint_roles,'dual_repairs_verified':108,'window_joins_verified':54,
        'budget_decisions_verified':162,'separate_Decimal_source_parser':True,'primary_kernel_or_optimizer_imported':False,
        'old_full_point_primal_and_shape_proofs_reused_not_globally_recomputed':True,'formal_proof_checker':False,'limits':p['limits']}


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('action',choices=['capture','replay']);cli.add_argument('--freeze-sha256',required=True);cli.add_argument('--study-sha256',required=True);cli.add_argument('--audit-sha256');a=cli.parse_args()
    source=record.STAGE/'results/study.json';path=record.STAGE/'results/audit.json';require(record.sha(source)==a.study_sha256,'external report pin')
    result=verify(record.load(source),a.freeze_sha256,a.study_sha256)
    if a.action=='capture':record.write(path,result)
    else:require(record.sha(path)==a.audit_sha256 and path.read_bytes()==record.encoded(result),'strict independent replay')
    print({'status':'PASS','study_sha256':a.study_sha256,'audit_sha256':record.sha(path),'counts':result['counts']})
