"""Pinned source parsers and accepted shape certificates, reused in place."""
import hashlib
from pathlib import Path
import sys
import types
PARENT=Path(__file__).resolve().parents[1]/'passive-relaxation-v1'
PINS={'record.py':'e6b7342b771f0c744b12d9f6e024efec7817e65c929a33703515eb7c74cbf0eb',
    'audit.py':'5dbfc97d63d1a28f11e3a90095e717c552d4cbb7094b3c560c52045ac27c8034','results/study.json':'c2ffce82c517500526d8c52fdf2dd6e6e8036d8bd1198e75a20f08275250cdbd',
    'results/audit.json':'8a9d85d660040ca52a0bd00e999aef4b5083d4c2d1b48f13e2f90ec2742a6cc0',
    'freeze.json':'2d6872746af6e58def7eedd3925cc7bca5d1859c7f6688995a53c89ea1ea3652'}
def module(name,filename,dependency=None):
    raw=(PARENT/filename).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PINS[filename]: raise ValueError('inherited source identity:'+filename)
    if name in sys.modules: return sys.modules[name]
    obj=types.ModuleType(name); obj.__file__=str(PARENT/filename); sys.modules[name]=obj
    previous=sys.modules.get('record')
    try:
        if dependency is not None: sys.modules['record']=dependency
        exec(compile(raw,obj.__file__,'exec'),obj.__dict__)
    finally:
        if previous is None: sys.modules.pop('record',None)
        else: sys.modules['record']=previous
    return obj
def primary(): return module('_spectrum_source_records','record.py')
def secondary(): return module('_spectrum_source_decimal','audit.py',primary())
def shape():
    api=primary()
    for n in ['results/study.json','results/audit.json','freeze.json']:
        if api.sha(PARENT/n)!=PINS[n]: raise ValueError('parent outcome identity:'+n)
    report=api.load(PARENT/'results/study.json'); audit=api.load(PARENT/'results/audit.json')
    if report['status']!=audit['status'] or report['status']!='PASS' or audit['study_sha256']!=PINS['results/study.json']: raise ValueError('parent shape audit')
    return report
