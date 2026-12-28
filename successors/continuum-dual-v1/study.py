"""Full exposed seed cohort;global continuum lower bounds and reused uppers."""
import argparse
from collections import Counter
from fractions import Fraction as F
import time
import kernel
import record
import sources


def run(p,pin,mode):
    began=time.monotonic();parent=record.load(record.OWNER/p['parent_report']);traces={r['id']:r for r in sources.primary()};proofs=[];tape=[]
    for old in parent['fits']:
        trace=traces[old['trace_id']];first=old['first_source_index'];times=trace['times'][first:];T=times[-1]-times[0]
        alphas=[(t-times[0])/T for t in times];values=[old['orientation']*v for v in trace['voltages'][first:]]
        weights=[[i,F(v)] for i,v in old['grid_dual_weights']]
        if sum(q for i,q in weights) or sum(abs(q) for i,q in weights)>1:raise ValueError('raw dual normalization')
        c=kernel.cover(weights,alphas,p);repaired=kernel.repair(weights,c['B_upper'],len(values));objective=sum(q*values[i] for i,q in repaired)
        tape.append({'fit_id':old['fit_id'],'breakpoints_x':c.pop('breakpoints_x')})
        proofs.append({'fit_id':old['fit_id'],'trace_id':old['trace_id'],'window_id':old['window_id'],'dictionary_id':old['dictionary_id'],
            'first_source_index':first,'sample_count':len(times),'window_duration_h':T,'normalized_times_sha256':record.digest(alphas),
            'canonical_time_voltage_sha256':trace['canonical_time_voltage_sha256'],'raw_dual_weights':weights,**c,
            'repaired_dual_weights':repaired,'repaired_dual_L1norm':sum(abs(q) for i,q in repaired),'all_rate_dual_objective_lower_V':objective,
            'old_dictionary_error_lower_V':old['minimum_uniform_error_bounds_V'][0]})
        print({'seed':len(proofs),'fit_id':old['fit_id'],'leaves':c['leaves'],'status':c['status']},flush=True)
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('primary wall budget')
    windows=[];screens=[]
    for i in range(0,len(proofs),2):
        ps=proofs[i:i+2];olds=parent['fits'][i:i+2];shape=F(olds[0]['accepted_shape_lower_V'])
        lower=max(F(0),shape,*(r['all_rate_dual_objective_lower_V'] for r in ps));upper=min(F(o['minimum_uniform_error_bounds_V'][1]) for o in olds)
        if lower>upper:raise ValueError('global primal/dual contradiction')
        fid=ps[0]['trace_id']+':'+ps[0]['window_id']
        windows.append({'window_fit_id':fid,'trace_id':ps[0]['trace_id'],'window_id':ps[0]['window_id'],'seed_ids':[r['fit_id'] for r in ps],
            'accepted_shape_lower_V':shape,'minimum_uniform_error_bounds_V':[lower,upper],'gap_V':upper-lower,'lower_strictly_above_shape':lower>shape,
            'parent_full_point_primal_and_shape_certificates_reused':True,'global_minimax_optimum_claimed':False})
        for b in p['uniform_error_budgets_V']:
            status='REFUTED_ALL_POSITIVE_RATES' if lower>F(b) else 'POSITIVE_SPECTRUM_WITNESS' if upper<=F(b) else 'UNRESOLVED_REALIZATION'
            screens.append({'window_fit_id':fid,'budget_V':b,'status':status,'old_shape_refuted':shape>F(b),'new_exclusion_beyond_shape':status=='REFUTED_ALL_POSITIVE_RATES' and shape<=F(b)})
    binding=record.covers(tape,mode,p)
    counts={'source_traces':len(traces),'unique_source_samples':sum(len(t['times']) for t in traces.values()),'windows':len(windows),'seeds':len(proofs),
        'nonempty_raw_seeds':sum(bool(r['raw_dual_weights']) for r in proofs),'empty_fallback_seeds':sum(not r['raw_dual_weights'] for r in proofs),
        'continuous_rate_cover_leaves':sum(r['leaves'] for r in proofs),'repair_gap_statuses':dict(Counter(r['status'] for r in proofs)),
        'lower_bounds_strictly_above_shape':sum(r['lower_strictly_above_shape'] for r in windows),'budget_screens':len(screens),
        'screen_statuses':dict(Counter(r['status'] for r in screens)),'new_exclusions_beyond_shape':sum(r['new_exclusion_beyond_shape'] for r in screens)}
    if (counts['source_traces'],counts['unique_source_samples'],counts['seeds'],counts['windows'],len(screens))!=(18,25938,108,54,162):raise ValueError('complete matrix denominator')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'parent_report_sha256':record.sha(record.OWNER/p['parent_report']),
        'cover_binding':binding,'proofs':proofs,'windows':windows,'budget_screens':screens,'counts':counts,'unit_roles':p['unit_roles'],'limits':p['limits']}


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('action',choices=['capture','replay']);cli.add_argument('--freeze-sha256',required=True);cli.add_argument('--study-sha256');a=cli.parse_args()
    p=record.checked(a.freeze_sha256);path=record.STAGE/'results/study.json';result=run(p,a.freeze_sha256,a.action)
    if a.action=='capture':record.write(path,result)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(result):raise ValueError('strict primary replay mismatch')
    print({'status':'PASS','study_sha256':record.sha(path),'counts':result['counts']})
