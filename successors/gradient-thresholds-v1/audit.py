"""Separate dual/witness audit and exact replay."""
import argparse
from collections import Counter
import threshold_records as record
import threshold_audit as domain

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['capture','replay']);parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');a=parser.parse_args()
    p=record.checked(a.freeze_sha256);target=record.HERE/'results/audit.json'
    try:
        assert record.sha(record.HERE/'results/study.json')==a.study_sha256
        if a.mode=='replay':assert record.sha(target)==a.audit_sha256
        raw,profiles=record.read_trials(record.HERE/'results/profiles.json.gz');report=record.load(record.HERE/'results/study.json');assert record.digest(raw)==report['profile_payload_sha256']
        counts=Counter();summary=domain.verify(report,profiles,p,a.freeze_sha256,counts)
        result={'status':'PASS','version':record.VERSION,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'summary':summary,'counts':dict(counts),
            'new_primary_optimizer_imported':False,'accepted_profile_arithmetic_and_written_theory_reused':True,
            'formal_proof_checker':False,'physical_validation':False,'operating_authority':'none'}
        record.checked(a.freeze_sha256)
        if a.mode=='capture':record.write(target,result)
        else:assert target.read_bytes()==record.encoded(result),'exact audit replay'
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts']})
    except Exception as e:
        fail=record.HERE/('results/first-failure-audit-'+a.mode+'.json')
        if not fail.exists():record.write(fail,{'status':'FAIL','type':type(e).__name__,'reason':str(e)})
        raise

if __name__=='__main__':main()
