"""Exclusive full reflection-minimum outcome and exact source-bound replay."""
import argparse
import json
import kernel
import record

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('mode',choices=['capture','replay']);cli.add_argument('--freeze-sha256',required=True);cli.add_argument('--study-sha256');a=cli.parse_args();p=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture':record.write(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':a.freeze_sha256,'preserve_on_failure':True})
    r=kernel.execute(p);r['freeze_sha256']=a.freeze_sha256
    if a.mode=='capture':record.write(path,r)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(r):raise ValueError('exact study replay differs')
    print(json.dumps({'status':'PASS','study_sha256':record.sha(path),'counts':r['counts']}))
