"""Complete source-window catalogue fits; all claims carried by certificates."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import time
import model
import record
import sources

def execute(pin,p,inp,mode):
    began=time.monotonic(); old=sources.shape(); shapes={v['fit_id']:v for v in old['window_fits']}
    traces=sources.primary().source(); taus=list(map(Q,inp['all_time_constants_h'])); grids={}; fits=[]; screens=[]; metadata=[]
    for trace in traces:
        sign=1 if trace['conditioning']=='charge' else -1; metadata.append({k:v for k,v in trace.items() if k not in ['times','voltages']})
        for window in inp['windows']:
            first=window['first_source_index']; times=trace['times'][first:]; relative=[t-times[0] for t in times]
            values=[sign*v for v in trace['voltages'][first:]]; gid=record.digest(relative)
            if gid not in grids: grids[gid]={'relative_times_sha256':gid,'sample_count':len(times),'rows':model.coefficients(relative,taus,p['basis_bits'])}
            previous=None
            for dictionary in inp['dictionaries']:
                indices=dictionary['indices']; basis=[[row[j] for j in indices] for row in grids[gid]['rows']]
                embedded=None
                if previous:
                    coarse,coarse_indices=previous; embedded=([coarse['amplitudes_V'][coarse_indices.index(j)] if j in coarse_indices else Q(0) for j in indices],coarse['offset_relative_to_last_oriented_V'])
                oldfit=shapes[trace['id']+':'+window['id']]; result=model.fit(basis,values,Q(oldfit['minimum_uniform_error_V']),p,embedded)
                fid=trace['id']+':'+window['id']+':'+dictionary['id']
                predictions=[]; eps=Q(p['coefficient_absolute_error_bound']); scale=2**p['basis_bits']; allowance=eps*sum(result['amplitudes_V'])
                for t,row in zip(times,basis,strict=True):
                    value=values[-1]+result['offset_relative_to_last_oriented_V']+sum(a*Q(v,scale) for a,v in zip(result['amplitudes_V'],row,strict=True))
                    predictions.append([t,value-allowance,value+allowance])
                fits.append({'fit_id':fid,'trace_id':trace['id'],'window_id':window['id'],'dictionary_id':dictionary['id'],
                    'first_source_index':first,'last_source_index':1440,'samples_checked':len(times),'orientation':sign,'basis_id':gid,
                    'prediction_enclosure_sha256':record.digest(predictions),**result})
                lower,upper=result['minimum_uniform_error_bounds_V']
                for budget in inp['uniform_error_budgets_V']:
                    e=Q(budget); screens.append({'fit_id':fid,'allowance_V':e,'status':'CATALOG_COMPATIBLE' if upper<=e else 'CATALOG_REFUTED' if lower>e else 'UNRESOLVED'})
                previous=(result,indices)
            if time.monotonic()-began>p['phase_wall_seconds']: raise ValueError('phase wall budget')
        print(json.dumps({'trace_id':trace['id'],'fits_completed':len(fits),'gap_statuses':dict(Counter(v['enclosure_status'] for v in fits))}),flush=True)
    basis=record.basis([grids[g] for g in sorted(grids)],mode)
    counts={'source_files':4,'source_acquired_blobs':7,'source_traces':len(traces),'unique_source_voltage_samples':sum(len(t['times']) for t in traces),
        'source_windows':54,'catalogue_fits':len(fits),'budget_screens':len(screens),'source_window_sample_roles':40014,
        'catalogue_sample_checks':sum(v['samples_checked'] for v in fits),'basis_grids':len(grids),
        'unique_basis_coefficients':sum(len(g['rows'])*len(taus) for g in grids.values()),
        'gap_statuses':dict(Counter(v['enclosure_status'] for v in fits)),'dual_seed_statuses':dict(Counter(v['dual_seed_status'] for v in fits)),
        'budget_statuses':dict(Counter(v['status'] for v in screens))}
    if (counts['source_traces'],counts['unique_source_voltage_samples'],len(fits),len(screens))!=(18,25938,108,324): raise ValueError('complete cohort cardinality')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_shape_study_sha256':sources.PINS['results/study.json'],
        'parent_shape_audit_sha256':sources.PINS['results/audit.json'],'counts':counts,'source_traces':metadata,'basis':basis,
        'fits':fits,'budget_screens':screens,'limits':p['limits'],'unit_roles':p['unit_roles'],'new_measurements':0,'new_source_bodies':0,
        'unrestricted_positive_spectrum_exclusion':False,'physical_RC_parameters_identified':False,'equilibrium_voltage_identified':False,
        'physical_validation':False,'prospective_validation':False,'energy_or_pack_performance_established':False,'operating_authority':'none'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['capture','replay']); parser.add_argument('--freeze-sha256',required=True); parser.add_argument('--study-sha256'); a=parser.parse_args()
    p=record.checked(a.freeze_sha256)
    if a.mode=='capture': record.write(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':a.freeze_sha256,'preserve_on_failure':True})
    obj=execute(a.freeze_sha256,p,record.load(record.HERE/'inputs.json'),a.mode); path=record.HERE/'results/study.json'
    if a.mode=='capture': record.write(path,obj)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(obj): raise ValueError('exact study replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':obj['counts']},sort_keys=True))
