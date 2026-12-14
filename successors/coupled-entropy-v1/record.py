"""Strict source-bound records;old scientific proofs are data,not imports."""
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

STAGE=Path(__file__).resolve().parent;OWNER=STAGE.parents[1];VERSION='en02/coupled-entropy/1.0.0'


def load(path):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate key')
            d[k]=v
        return d
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))


def pack(x):
    if isinstance(x,F):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [pack(v) for v in x]
    return x


def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path,obj):
    path=Path(path);raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('bounded report')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)


def source(p):
    d=load(OWNER/p['parent_report']);a=load(OWNER/p['parent_audit'])
    if d['status']!=a['status'] or a['status']!='PASS' or a['study_sha256']!=sha(OWNER/p['parent_report']):raise ValueError('accepted parent proof')
    if len(d['views'])!=147 or len(d['source_rows'])!=1470:raise ValueError('complete parent cohort')
    return d


def checked(pin):
    if sha(STAGE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,mapping in [(STAGE,load(STAGE/'freeze.json')['files_sha256']),(OWNER,load(STAGE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            path=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path)!=h:raise ValueError('source pin:'+n)
    return load(STAGE/'protocol.json')
