"""Versioned certificate correction; original primary report stays immutable."""
import argparse
from collections import Counter
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
import support_records as record
import corrected_support_audit as auditor
VERSION='en02/off-half-support/1.0.1'

def checked(pin):
    if record.sha(HERE/'freeze.json')!=pin:raise ValueError('external correction freeze')
    for n,h in record.load(HERE/'freeze.json')['files_sha256'].items():
        path=HERE/n
        if path.is_symlink() or not path.resolve().is_relative_to(HERE) or record.sha(path)!=h:raise ValueError('correction source')
    p=record.load(HERE/'protocol.json');record.checked(p['parent_freeze_sha256'])
    for name,key in [('results/study.json','parent_study_sha256'),('results/first-failure-audit-capture.json','first_failure_sha256')]:
        if record.sha(HERE.parent/name)!=p[key]:raise ValueError('parent/failure pin')
    return p

def verify(report,pin,study_pin):
    p=checked(pin);assert study_pin==p['parent_study_sha256']
    counts=Counter();summary=auditor.verify(report,record.load(HERE.parent/'protocol.json'),p['parent_freeze_sha256'],counts)
    return {'status':'PASS','version':VERSION,'freeze_sha256':pin,'parent_freeze_sha256':p['parent_freeze_sha256'],
        'study_sha256':study_pin,'original_first_audit_failed':True,'primary_report_or_numerical_outcomes_changed':False,
        'summary':summary,'counts':dict(counts),'primary_math_or_root_finder_imported':False,
        'shared_source_and_written_entropy_Poincare_theory':True,'formal_proof_checker':False,'physical_validation':False,'operating_authority':'none'}

def main():
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True)
    p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    checked(a.freeze_sha256);target=HERE/'results/audit.json'
    try:
        if a.mode=='replay' and record.sha(target)!=a.audit_sha256:raise ValueError('external corrected audit pin')
        result=verify(record.load(HERE.parent/'results/study.json'),a.freeze_sha256,a.study_sha256);checked(a.freeze_sha256)
        if a.mode=='capture':record.write(target,result)
        elif target.read_bytes()!=record.encoded(result):raise ValueError('corrected audit exact replay')
        print({'status':'PASS','sha256':record.sha(target),'counts':result['counts']})
    except Exception as e:
        path=HERE/('results/first-failure-audit-'+a.mode+'.json')
        if not path.exists():record.write(path,{'status':'FAIL','type':type(e).__name__,'reason':str(e)})
        raise

if __name__=='__main__':main()
