"""Exclusive complete inherited boundary matrix and exact replay."""
import argparse
from collections import Counter
import sixth_records as record
import sixth_model as model

def execute(pin,p):
    parent=record.cohort();rows=[model.boundary(locus,side,p) for locus in parent['loci'] if locus['status']=='CONTINUOUS_LOCUS_ENCLOSED' for side in ['lower','upper']]
    interactions=[{'w':l['w'],'parent_status':l['status'],'boundary_views':2 if l['status']=='CONTINUOUS_LOCUS_ENCLOSED' else 0} for l in parent['loci']]
    counts={'source_views_preserved':147,'source_states_preserved':1470,'inherited_interactions':7,'boundary_views':len(rows),'boundary_statuses':dict(Counter(r['classification'] for r in rows)),
        'fixed_finite_trials':sum(len(r['trials']) for r in rows),'finite_trial_statuses':dict(Counter(t['status'] for r in rows for t in r['trials']))}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),'proof':model.proof_card(),'boundaries':rows,'interactions':interactions,'counts':counts,
        'source_view_ids':[r['view_id'] for r in parent['rows']],'source_state_ids':[r['case_id'] for r in parent['source_rows']],'source_state_payload_sha256':record.digest(record.encoded(parent['source_rows'])),
        'units':{'mean':'1','w':'1','b':'1','free_energy':'1','amplitude':'1'},'limits':p['limits'],'new_measurements':0,'operating_authority':'none'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');a=parser.parse_args();p=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    try:
        if a.mode=='replay':assert record.sha(path)==a.study_sha256
        result=execute(a.freeze_sha256,p);record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write(path,result)
        else:assert path.read_bytes()==record.encoded(result),'exact primary replay'
        print({'status':'PASS','sha256':record.sha(path),'counts':result['counts']})
    except Exception as e:
        fail=record.HERE/('results/first-failure-primary-'+a.mode+'.json')
        if not fail.exists():record.write(fail,{'status':'FAIL','type':type(e).__name__,'reason':str(e)})
        raise
if __name__=='__main__':main()
