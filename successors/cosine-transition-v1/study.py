"""Full 1470-state/11760-trial capture and exact logical-payload replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import cosine_records as record
import cosine_inputs as source
import cosine_math as model

def execute(pin,p,state):
    cases,parents,linear=source.cohort();trials=[];rows=[];began=time.monotonic()
    for ci,old in enumerate(cases):
        state['case_id']=old['case_id'];w,b,m=map(Q,[old['w'],old['b'],old['mean']])
        selected=[model.ramp_trial(ci,pi,w,b,m) for pi in range(len(model.PAIRS))]
        trials.extend(selected);rows.append(model.classify(old,selected,parents[ci]))
        if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('trial phase cap')
    payload=record.encoded(trials)
    uniforms={w+':'+m:model.strings(model.potential(Q(w),Q(m))) for w in dict.fromkeys(r['w'] for r in cases) for m in dict.fromkeys(r['mean'] for r in cases)}
    pairs={w+':'+str(i):model.pair_card(Q(w),l) for w in dict.fromkeys(r['w'] for r in cases) for i,l in enumerate(model.PAIRS)}
    gradients={b+':'+str(i):model.strings(model.gradient(Q(b),l)) for b in dict.fromkeys(r['b'] for r in cases) for i,l in enumerate(model.PAIRS)}
    counts={'states':len(rows),'trial_slots':len(trials),'trial_statuses':dict(Counter(r['status'] for r in trials)),
        'state_statuses':dict(Counter(r['status'] for r in rows)),'negative_mode_witnesses':sum(r['negative_mode'] is not None for r in rows),
        'uniform_potential_cards':len(uniforms),'pair_coefficient_cards':len(pairs),'gradient_cards':len(gradients),
        'paired_trial_order':dict(Counter(source.order(a,b) for a,b in zip(trials,linear,strict=True))),
        'new_strict_local_exclusions':sum(a['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL' and b['status']=='UNIFORM_STRICT_LOCAL_GLOBAL_UNRESOLVED' for a,b in zip(rows,parents,strict=True))}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'rows':rows,'counts':counts,'trial_payload_sha256':record.digest(payload),'trial_payload_bytes':len(payload),
        'coefficients':{'uniform_potentials':uniforms,'pair_coefficients':pairs,'gradients':gradients},
        'new_source_states':0,'new_measurements':0,'stationary_trial_profiles_claimed':False,'full_miscibility_map_solved':False,
        'nonlinear_dynamics_or_barriers_computed':False,'physical_validation':False,'operating_authority':'none'},payload

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256')
    a=p.parse_args();settings=record.checked(a.freeze_sha256);target=record.HERE/'results/study.json';data=record.HERE/'results/trials.json.gz';state={}
    try:
        if a.mode=='replay' and record.sha(target)!=a.study_sha256:raise ValueError('external study pin')
        report,raw=execute(a.freeze_sha256,settings,state);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write_trials(data,raw);record.write(target,report)
        else:
            assert data.exists() and record.read_trials(data)[0]==raw
            assert target.read_bytes()==record.encoded(report)
        print({'status':'PASS','sha256':record.sha(target),'counts':report['counts'],'trial_payload_sha256':record.digest(raw)})
    except Exception as e:
        path=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not path.exists():record.write(path,{'status':'FAIL','type':type(e).__name__,'reason':str(e),'progress':state})
        raise

if __name__=='__main__':main()
