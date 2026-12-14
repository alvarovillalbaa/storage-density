"""All finite endpoint pairs on the predefined unresolved cohort;exact replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import endpoint_records as record
import endpoint_inputs as source
import endpoint_math as model

def execute(pin,p,state):
    prior,targets=source.cohort();pairs=source.catalog(p);target_set=set(targets);rows=[];trials=[];began=time.monotonic()
    assert len(pairs)==300 and len(targets)*len(pairs)==28200
    for ci,old in enumerate(prior):
        state['case_id']=old['case_id'];selected=None;offset=None
        if ci in target_set:
            w,b,m=map(Q,(old['w'],old['b'],old['mean']));offset=len(trials)
            selected=[model.trial(ci,i,w,b,m,pair) for i,pair in enumerate(pairs)];trials.extend(selected)
        rows.append(model.classify(old,selected,pairs,offset))
        if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    ws=list(dict.fromkeys(prior[i]['w'] for i in targets));bs=list(dict.fromkeys(prior[i]['b'] for i in targets));knots=list(map(Q,p['endpoint_knots']))
    potentials={w+':'+str(x):model.strings(model.potential(Q(w),x)) for w in ws for x in knots}
    integrals={w+':'+str(i):model.pair_card(Q(w),Q(pair['l']),Q(pair['h'])) for w in ws for i,pair in enumerate(pairs)}
    gradients={b+':'+str(i):model.strings(model.gradient(Q(b),Q(pair['l']),Q(pair['h']))) for b in bs for i,pair in enumerate(pairs)}
    payload=record.encoded(trials)
    counts={'source_states':len(rows),'searched_states':len(targets),'retained_states':len(rows)-len(targets),'endpoint_knots':len(knots),'endpoint_pairs':len(pairs),
        'symmetric_pairs':sum(p['symmetric'] for p in pairs),'asymmetric_pairs':sum(not p['symmetric'] for p in pairs),'trial_slots':len(trials),
        'trial_statuses':dict(Counter(t['status'] for t in trials)),'state_statuses':dict(Counter(r['status'] for r in rows)),
        'new_exclusion_reasons':dict(Counter(r['new_exclusion_reason'] for r in rows if r['searched'])),
        'new_uniform_exclusions':sum(r['searched'] and r['status']=='UNIFORM_STRICT_LOCAL_NOT_GLOBAL' for r in rows),
        'potential_cards':len(potentials),'pair_integral_cards':len(integrals),'gradient_cards':len(gradients)}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'rows':rows,'pairs':pairs,'target_case_ids':[prior[i]['case_id'] for i in targets],'counts':counts,
        'coefficients':{'potentials':potentials,'pair_integrals':integrals,'gradients':gradients},'trial_payload_sha256':record.digest(payload),'trial_payload_bytes':len(payload),
        'limits':p['limits'],'new_source_states':0,'new_measurements':0,'physical_validation':False,'stationary_profiles_claimed':False,
        'full_miscibility_map_solved':False,'continuous_endpoint_optimization_claimed':False,'operating_authority':'none'},payload

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');a=parser.parse_args()
    p=record.checked(a.freeze_sha256);target=record.HERE/'results/study.json';data=record.HERE/'results/trials.json.gz';state={}
    try:
        if a.mode=='replay':assert record.sha(target)==a.study_sha256
        result,raw=execute(a.freeze_sha256,p,state);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write_trials(data,raw);record.write(target,result)
        else:assert record.read_trials(data)[0]==raw and target.read_bytes()==record.encoded(result),'exact logical replay'
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts'],'trial_payload_sha256':record.digest(raw)})
    except Exception as e:
        fail=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not fail.exists():record.write(fail,{'status':'FAIL','type':type(e).__name__,'reason':str(e),'progress':state})
        raise

if __name__=='__main__':main()
