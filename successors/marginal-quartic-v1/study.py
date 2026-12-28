"""Locally frozen complete marginal matrix;exclusive first outcomes."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import quartic_records as record
import quartic_model as model

def execute(pin,p):
    parent=record.cohort();rows=[model.classify(v,p) for v in parent['views']];ws=list(dict.fromkeys(v['w'] for v in parent['views']));loci=[model.locus(Q(w),p['root_bits']) for w in ws]
    counts={'source_views':len(rows),'source_states_preserved':len(parent['source_rows']),'marginal_statuses':dict(Counter(r['status'] for r in rows)),
        'interaction_locus_statuses':dict(Counter(r['status'] for r in loci)),'finite_negative_witnesses':sum(r['finite_trial'] is not None for r in rows),
        'continuous_negative_quartic_mean_bands':sum(r.get('negative_quartic_open_mean_bands',0) for r in loci),'continuous_positive_quartic_mean_bands':sum(r.get('positive_quartic_open_mean_band',0) for r in loci)}
    return {'status':'PASS','version':record.VERSION,'freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),'rows':rows,'loci':loci,'counts':counts,
        'source_rows':parent['source_rows'],'units':{'mean':'1','w':'1','b':'1','free_energy':'1','amplitude':'1'},'limits':p['limits'],'new_measurements':0,'operating_authority':'none'}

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
