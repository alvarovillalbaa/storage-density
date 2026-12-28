"""Capture and replay active-pulse interval fits and their source audit."""
import argparse
import json
import sys

import record


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay'))
    cli.add_argument('phase',choices=('study','audit'))
    cli.add_argument('--freeze-sha256',required=True)
    cli.add_argument('--study-sha256')
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    folder = record.HERE/'results'
    path = folder/(a.phase+'.json')
    study_file = folder/'study.json'
    capture = a.mode=='capture'
    if not capture or a.phase=='audit':
        record.need(record.sha(study_file)==a.study_sha256,'explicit study identity')
    if not capture and a.phase=='audit':
        record.need(record.sha(path)==a.audit_sha256,'explicit audit identity')
    if capture:
        record.write(folder/('first-'+a.phase+'-attempt.json'),
                     {'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'exclusive':True})
    if a.phase=='study':
        import study
        record.need(record.sha(record.KERNEL)==record.KERNEL_SHA,'bound affine kernel')
        result = study.run(a.freeze_sha256,p)
    else:
        record.need(not {'study','kernel','_gitt_pulse_affine'} & sys.modules.keys(),'no primary fitting code')
        import audit
        result = audit.run(record.load(study_file),a.freeze_sha256,p,a.study_sha256)
    if capture:
        record.write(path,result)
    else:
        record.need(path.read_bytes()==record.encoded(result),'exact phase replay')
    print(json.dumps({'status':'PASS','counts':result['counts'],'sha256':record.sha(path)},sort_keys=True))


if __name__=='__main__':
    main()
