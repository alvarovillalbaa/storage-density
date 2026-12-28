"""Capture the first complete comparison and replay it without writes."""
import argparse
import json

import record


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode',choices=('capture','replay'))
    cli.add_argument('phase',choices=('study','audit'))
    cli.add_argument('--freeze-sha256',required=True)
    cli.add_argument('--study-sha256')
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    protocol = record.checked(a.freeze_sha256)
    directory = record.HERE/'results'
    target = directory/(a.phase+'.json')
    source = directory/'study.json'
    if a.phase == 'audit' or a.mode == 'replay':
        record.need(record.sha(source) == a.study_sha256,'source study identity')
    if a.phase == 'audit' and a.mode == 'replay':
        record.need(record.sha(target) == a.audit_sha256,'independent audit identity')
    if a.mode == 'capture':
        record.write(directory/('first-'+a.phase+'-attempt.json'),
                     {'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'exclusive':True})
    if a.phase == 'study':
        import study
        output = study.run(a.freeze_sha256,protocol)
    else:
        import sys
        record.need('bounds' not in sys.modules and 'study' not in sys.modules,'independent process')
        import audit
        output = audit.verify(record.load(source),protocol,a.freeze_sha256,a.study_sha256)
    if a.mode == 'capture':
        record.write(target,output)
    else:
        record.need(target.read_bytes() == record.encoded(output),'exact phase replay')
    print(json.dumps({'status':'PASS','counts':output['counts'],'sha256':record.sha(target)},sort_keys=True))


if __name__ == '__main__':
    main()
