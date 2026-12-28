"""Exclusive first capture and exact immutable replay."""
import argparse
import json
import record
from model import execute


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['capture','replay']); p.add_argument('--freeze-sha256',required=True); p.add_argument('--study-sha256'); a=p.parse_args()
    protocol=record.checked(a.freeze_sha256)
    if a.mode=='capture': record.exclusive(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':a.freeze_sha256,'preserve_on_failure':True})
    result=execute(a.freeze_sha256,protocol); path=record.HERE/'results/study.json'
    if a.mode=='capture': record.exclusive(path,result)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(result): raise ValueError('exact study replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':result['counts']},sort_keys=True))
