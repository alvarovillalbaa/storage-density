"""All exposed source windows and authored budgets; no RC or equilibrium fit."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import product
import time
import record
import model


def run(protocol,inp,pin):
    began=time.monotonic();traces=record.source();fits=[];screens=[];metadata=[]
    for trace in traces:
        metadata.append({k:v for k,v in trace.items() if k not in ['times','voltages']})
        sign=1 if trace['conditioning']=='charge' else -1
        for w in inp['windows']:
            first=w['first_source_index'];times=trace['times'][first:];values=[sign*v for v in trace['voltages'][first:]]
            result=model.fit(times,values);name=trace['id']+':'+w['id']
            fits.append(dict(result,fit_id=name,trace_id=trace['id'],window_id=w['id'],first_source_index=first,last_source_index=len(trace['times'])-1,orientation=sign))
            for allowance in inp['uniform_error_budgets_V']:
                screens.append({'fit_id':name,'allowance_V':Q(allowance),'minimum_uniform_error_V':result['minimum_uniform_error_V'],
                    'status':'SHAPE_COMPATIBLE_ONLY' if result['minimum_uniform_error_V']<=Q(allowance) else 'POSITIVE_RC_SHAPE_REFUTED_FOR_BUDGET'})
        if time.monotonic()-began>protocol['phase_wall_seconds']:raise ValueError('phase wall cap')
    slow=[model.slow_mode(c,e,T) for c,e,T in product(inp['hidden_mode_amplitudes_V'],inp['hidden_mode_tolerances_V'],inp['hidden_mode_horizons_h'])]
    counts={'source_files':4,'source_acquired_blobs':7,'source_traces':len(traces),'unique_source_voltage_samples':sum(len(t['times']) for t in traces),
        'source_window_fits':len(fits),'window_sample_checks':sum(r['samples_checked'] for r in fits),'budget_screens':len(screens),
        'screen_statuses':dict(Counter(r['status'] for r in screens)),'hidden_slow_mode_controls':len(slow)}
    assert len(traces)==inp['source_traces']==18 and counts['unique_source_voltage_samples']==inp['source_samples'] and len(fits)==54 and len(screens)==162 and len(slow)==27
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'parent_study_sha256':record.sha(record.PARENT/'results/study.json'),'parent_audit_sha256':record.sha(record.PARENT/'results/audit.json'),'counts':counts,
        'source_traces':metadata,'window_fits':fits,'budget_screens':screens,'hidden_slow_modes':slow,'budgets_are_authored':True,
        'new_measurements':0,'new_source_bodies':0,'passive_RC_existence_established':False,'equilibrium_voltage_identified':False,
        'physical_noise_or_model_error_identified':False,'physical_validation':False,'energy_or_pack_performance_established':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    protocol=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture' and path.exists():raise ValueError('preserve first capture')
    if a.mode=='replay' and record.sha(path)!=a.study_sha256:raise ValueError('external study pin')
    obj=run(protocol,record.load(record.HERE/'inputs.json'),a.freeze_sha256)
    if a.mode=='capture':record.write(path,obj)
    elif path.read_bytes()!=record.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
