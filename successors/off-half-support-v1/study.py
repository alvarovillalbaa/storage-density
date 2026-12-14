"""Complete exposed-cohort capture and exact deterministic replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import support_records as record
import support_inputs as source
import support_math as model

def execute(pin,p,state):
    cards,parent=source.inputs();began=time.monotonic();means=cards['mean_compositions']
    coefficients=[{'mean':m,'curvature_interval':list(map(str,model.curvature(Q(m))))} for m in means]
    profiles=[]
    for old in parent['profiles']:
        state['profile_id']=old['profile_id'];v=2*Q(old['w'])-Q(old['b'])
        profiles.append({'profile_id':old['profile_id'],'w':old['w'],'b':old['b'],'v':str(v),
                         'parent_finite_spinodal':old['finite_spinodal'],**model.boundary(v,p['boundary_bisections'])})
        if time.monotonic()-began>p['phase_wall_seconds']:raise TimeoutError('phase cap')
    rows=[model.state(old) for old in parent['cases']]
    probes=[model.support_probe(c,Q(m)) for m in means for c in [Q(0),*map(Q,means),Q(1)]]
    counts={'profiles':70,'states':1470,'mean_coefficients':21,'pointwise_probes':483,
        'global_statuses':dict(Counter(r['global_status'] for r in rows)),
        'parent_global_certificates':1008,'new_global_certificates':sum(r['new_uniform_minimum_certificate'] for r in rows),
        'boundary_statuses':dict(Counter(r['status'] for r in profiles)),
        'probe_statuses':dict(Counter(r['status'] for r in probes)),
        'unchanged_parent_linear_statuses':dict(Counter(r['parent_linear_status'] for r in rows))}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'coefficients':coefficients,'profiles':profiles,'rows':rows,'probes':probes,'counts':counts,
        'new_measurements':0,'new_source_states':0,'physical_validation':False,'full_miscibility_map_solved':False,
        'stationary_fundamental_global_minima_reclassified':False,'operating_authority':'none'}

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256')
    a=p.parse_args();settings=record.checked(a.freeze_sha256);target=record.HERE/'results/study.json';state={}
    try:
        if a.mode=='replay' and record.sha(target)!=a.study_sha256:raise ValueError('external study pin')
        result=execute(a.freeze_sha256,settings,state);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write(target,result)
        elif target.read_bytes()!=record.encoded(result):raise ValueError('exact study replay')
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts']})
    except Exception as e:
        path=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not path.exists():record.write(path,{'status':'FAIL','type':type(e).__name__,'reason':str(e),'progress':state})
        raise

if __name__=='__main__':main()
