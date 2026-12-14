"""Complete authored finite-gradient matrix with exact rational outputs."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import record
import model


def run(p,inp,pin):
    began=time.monotonic();profiles=[];cases=[];trials=[]
    for wi,w in enumerate(inp['interaction_w']):
        for bi,b in enumerate(inp['first_mode_gradient_b']):
            prof=model.profile(w,b);prof['profile_id']=f'w{wi}:b{bi}';profiles.append(prof)
            selected=[]
            for xi,x in enumerate(inp['mean_compositions']):
                row=model.state(w,x,b,p['max_mode_index']);row.update(case_id=f'w{wi}:b{bi}:x{xi}',profile_id=prof['profile_id']);selected.append(row);cases.append(row)
            prof['sampled_linear_statuses']=dict(Counter(r['linear_status'] for r in selected))
            for ai,a in enumerate(inp['center_cosine_amplitudes']):
                row=model.trial(w,b,a,p['entropy_terms']);row.update(trial_id=f'w{wi}:b{bi}:a{ai}',profile_id=prof['profile_id']);trials.append(row)
            if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('phase wall cap')
    assert len(profiles)==p['profile_count'] and len(cases)==p['state_count'] and len(trials)==p['energy_trial_count']
    assert all(r['energy_change_interval'][1]-r['energy_change_interval'][0]<=Q(p['energy_interval_width_max']) for r in trials)
    counts={'profiles':len(profiles),'cases':len(cases),'retained_modes':sum(len(r['modes']) for r in cases),'infinite_tail_certificates':len(cases),
        'energy_trials':len(trials),'linear_statuses':dict(Counter(r['linear_status'] for r in cases)),
        'negative_bulk_without_growing_modes':sum(r['bulk_curvature']<0 and r['linear_status']!='GROWING' for r in cases),
        'global_uniform_minimum_certified_cases':sum(r['global_status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM' for r in cases),
        'largest_growth_tie_cases':sum(len(r['largest_growth_modes'])>1 for r in cases),'energy_trial_statuses':dict(Counter(r['status'] for r in trials))}
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'profiles':profiles,'cases':cases,'energy_trials':trials,'counts':counts,'new_measurements':0,'physical_material_parameters_identified':False,'physical_validation':False,
        'nonlinear_time_evolution_computed':False,'finite_domain_miscibility_gap_solved':False,'full_cell_or_pack_energy_predicted':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    protocol=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture' and path.exists():raise ValueError('preserve first capture')
    if a.mode=='replay' and record.sha(path)!=a.study_sha256:raise ValueError('external study pin')
    obj=run(protocol,record.load(record.HERE/'inputs.json'),a.freeze_sha256)
    if a.mode=='capture':record.write(path,obj)
    elif path.read_bytes()!=record.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
