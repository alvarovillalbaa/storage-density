"""Complete continuous-gradient threshold matrix and exact logical replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import threshold_records as record
import threshold_inputs as source
import threshold_math as model

def execute(pin,p,state):
    prior,ws,means,pairs=source.cohort();views=source.views();rows=[];profiles=[];began=time.monotonic();tolerance=Q(p['threshold_tolerance'])
    assert len(views)==147 and len(pairs)==300 and len(views)*len(pairs)==44100
    for vi,view in enumerate(views):
        state['view_id']=view['view_id'];selected=[model.profile(vi,i,Q(view['w']),Q(view['mean']),pair,tolerance) for i,pair in enumerate(pairs)]
        profiles.extend(selected);rows.append(model.summarize(view,selected,pairs))
        if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    lookup={(v['w'],v['mean']):v for v in rows};source_rows=[model.classify(r,lookup[r['w'],r['mean']]) for r in prior]
    knots=sorted({Q(pair[k]) for pair in pairs for k in ['l','h']})
    coefficients={'potentials':{w+':'+str(x):model.shape.strings(model.shape.potential(Q(w),x)) for w in ws for x in knots},
        'pair_integrals':{w+':'+str(i):model.shape.pair_card(Q(w),Q(pair['l']),Q(pair['h'])) for w in ws for i,pair in enumerate(pairs)},
        'gradient_per_b':{str(i):model.shape.strings(model.shape.gradient(Q(1),Q(pair['l']),Q(pair['h']))) for i,pair in enumerate(pairs)},
        'kappas':{m:model.shape.strings(model.kappa(Q(m))) for m in means}}
    eligible=[r for r in profiles if r['status']=='ELIGIBLE'];payload=record.encoded(profiles)
    counts={'source_states':len(source_rows),'parameter_views':len(rows),'endpoint_pairs':len(pairs),'profile_slots':len(profiles),'profile_statuses':dict(Counter(r['status'] for r in profiles)),
        'threshold_statuses':dict(Counter(r['threshold_status'] for r in eligible)),'band_statuses':dict(Counter(v['metastable_band_status'] for v in rows)),
        'all_field_critical_statuses':dict(Counter(v['all_field_critical_status'] for v in rows)),
        'source_state_statuses':dict(Counter(r['status'] for r in source_rows)),'potential_cards':175,'pair_integral_cards':2100,'gradient_cards':300,'kappa_cards':21}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'views':rows,'source_rows':source_rows,'pairs':pairs,'coefficients':coefficients,'counts':counts,
        'profile_payload_sha256':record.digest(payload),'profile_payload_bytes':len(payload),'limits':p['limits'],
        'new_source_states':0,'new_measurements':0,'physical_validation':False,'full_phase_map_solved':False,
        'continuous_endpoint_optimization_claimed':False,'stationary_trial_profiles_claimed':False,'operating_authority':'none'},payload

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');a=parser.parse_args()
    p=record.checked(a.freeze_sha256);target=record.HERE/'results/study.json';data=record.HERE/'results/profiles.json.gz';state={}
    try:
        if a.mode=='replay':assert record.sha(target)==a.study_sha256
        result,raw=execute(a.freeze_sha256,p,state);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write_trials(data,raw);record.write(target,result)
        else:assert record.read_trials(data)[0]==raw and target.read_bytes()==record.encoded(result),'exact logical replay'
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts'],'profile_payload_sha256':record.digest(raw)})
    except Exception as e:
        fail=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not fail.exists():record.write(fail,{'status':'FAIL','type':type(e).__name__,'reason':str(e),'progress':state})
        raise

if __name__=='__main__':main()
