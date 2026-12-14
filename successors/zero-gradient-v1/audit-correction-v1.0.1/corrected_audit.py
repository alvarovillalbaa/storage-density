"""Pinned audit correction: exact mean-half lever symmetry before Decimal checks."""
import argparse
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent; PARENT=HERE.parent
sys.path.insert(0,str(PARENT))
import record
PARENT_FREEZE='6d1d6a46f2cce7df0b17c7931073691a655823fae6c4b6d6a8d39f1366057c72'
AUDIT_SOURCE='d7b5b3215f852fbfe4e762cd827b84d21f30f26d6aa50eafb26f72bac9352d9a'
NEEDLE='                true_a=roots[str(wq)]; fraction=(1-true_a-m)/(1-2*true_a)\n'
REPLACEMENT=NEEDLE+"                if mq==Q(1,2): fraction=D('0.5')  # Exact symmetric lever identity.\n"


def checked(pin):
    if record.sha(HERE/'freeze.json')!=pin: raise ValueError('external correction freeze differs')
    for name,h in record.load(HERE/'freeze.json')['files_sha256'].items():
        path=Path(name)
        if path.is_absolute() or '..' in path.parts or (HERE/path).is_symlink() or record.sha(HERE/path)!=h:
            raise ValueError('correction source changed:'+name)
    return record.checked(PARENT_FREEZE)


def verifier():
    path=PARENT/'audit.py'
    if record.sha(path)!=AUDIT_SOURCE: raise ValueError('original audit source differs')
    source=path.read_text()
    if source.count(NEEDLE)!=1: raise ValueError('exact correction site differs')
    namespace={'__name__':'_zero_gradient_corrected_audit','__file__':str(path)}
    exec(compile(source.replace(NEEDLE,REPLACEMENT),str(path)+'[exact-symmetry-v1.0.1]','exec'),namespace)
    return namespace['verify']


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['capture','replay']); p.add_argument('--freeze-sha256',required=True)
    p.add_argument('--correction-freeze-sha256',required=True); p.add_argument('--study-sha256',required=True); p.add_argument('--audit-sha256'); a=p.parse_args()
    if a.freeze_sha256!=PARENT_FREEZE: raise ValueError('parent freeze differs')
    protocol=checked(a.correction_freeze_sha256)
    if record.sha(PARENT/'results/study.json')!=a.study_sha256: raise ValueError('external study differs')
    if a.mode=='capture': record.exclusive(HERE/'results/first-audit-attempt.json',{'parent_freeze_sha256':PARENT_FREEZE,'correction_freeze_sha256':a.correction_freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    result=verifier()(record.load(PARENT/'results/study.json'),protocol,PARENT_FREEZE)
    result.update(version='en02/zero-gradient-audit/1.0.1',freeze_sha256=PARENT_FREEZE,
        correction_freeze_sha256=a.correction_freeze_sha256,study_sha256=a.study_sha256,
        original_audit_sha256=AUDIT_SOURCE,exact_mean_half_identity_applied=True,
        source_copy_created=False,original_failed_audit_preserved=True)
    if 'model' in sys.modules: raise ValueError('primary model imported')
    path=HERE/'results/audit.json'
    if a.mode=='capture': record.exclusive(path,result)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(result): raise ValueError('corrected exact replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':result},sort_keys=True))
