"""Complete all-field bound cohort,with old labels retained verbatim."""
import argparse
from collections import Counter
from fractions import Fraction as F
import time
import kernel
import record


def run(p,pin):
    began=time.monotonic();parent=record.source(p);means=list(dict.fromkeys(v['mean'] for v in parent['views']))
    constants=[kernel.composition(m) for m in means];by_mean={c['mean']:c for c in constants}
    views=[kernel.view(v,by_mean[v['mean']],p['primary']['maximum_auxiliary_supremum_width']) for v in parent['views']]
    keys={(v['w'],v['mean']):v for v in views};states=[]
    for old in parent['source_rows']:
        view=keys[old['w'],old['mean']];new_gate=F(old['b'])>=F(view['new_critical_b_interval'][1])
        already=old['status']=='UNIFORM_UNIQUE_GLOBAL_MINIMUM';new=new_gate and not already
        if new and old['status'] in ['UNIFORM_UNSTABLE_NOT_GLOBAL','UNIFORM_STRICT_LOCAL_NOT_GLOBAL']:raise ValueError('old non-global contradiction')
        states.append({'case_id':old['case_id'],'view_id':view['view_id'],'w':old['w'],'mean':old['mean'],'b':old['b'],
            'parent_status':old['status'],'coupled_global_gate':new_gate,'new_uniform_global_certificate':new})
    targets=[r for r in views if r['action']=='NEW_ALL_FIELD_UPPER']
    counts={'parameter_views':len(views),'composition_constants':len(constants),'target_views':len(targets),'reused_identified_views':len(views)-len(targets),
        'strictly_improved_upper_bounds':sum(r['strict_upper_gain_lower']>0 for r in targets),
        'positive_midpoint_coercivity':sum(r['L2_coercivity_lower'] is not None and r['L2_coercivity_lower']>0 for r in targets),
        'scalar_methods':dict(Counter(r['scalar_certificate']['method'] for r in targets)),
        'source_states':len(states),'parent_state_statuses':dict(Counter(r['parent_status'] for r in states)),
        'new_uniform_global_certificates':sum(r['new_uniform_global_certificate'] for r in states),'exact_new_phase_boundaries':0}
    if (len(views),len(constants),len(targets),len(states))!=(147,21,56,1470):raise ValueError('complete registered cohort')
    if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('primary phase cap')
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'parent_report_sha256':record.sha(record.OWNER/p['parent_report']),
        'parent_audit_sha256':record.sha(record.OWNER/p['parent_audit']),'composition_constants':constants,'views':views,'source_states':states,
        'counts':counts,'limits':p['limits'],'parent_lower_and_identified_proofs_reused':True,'scalar_witness_is_composition_field':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');args=parser.parse_args()
    p=record.checked(args.freeze_sha256);path=record.STAGE/'results/study.json';result=run(p,args.freeze_sha256)
    if args.action=='capture':record.write(path,result)
    elif record.sha(path)!=args.study_sha256 or path.read_bytes()!=record.encoded(result):raise ValueError('strict study replay')
    print({'status':'PASS','study_sha256':record.sha(path),'counts':result['counts']})
