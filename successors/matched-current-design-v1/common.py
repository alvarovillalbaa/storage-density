"""Exact records, immutable source admission and bounded write-once evidence."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1]
VERSION='en02/matched-current-design/1.0.0'

def pairs(items):
    out={}
    for k,v in items:
        if k in out:raise ValueError('duplicate JSON key')
        out[k]=v
    return out

def pack(v):
    if isinstance(v,Q):return {'$q':str(v)}
    if isinstance(v,dict):return {k:pack(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)):return [pack(x) for x in v]
    return v

def unpack(v):
    if isinstance(v,dict):
        if set(v)=={'$q'}:return Q(v['$q'])
        return {k:unpack(x) for k,x in v.items()}
    if isinstance(v,list):return [unpack(x) for x in v]
    return v

def load(p):
    def invalid(v):raise ValueError('nonfinite JSON: '+v)
    return unpack(json.loads(Path(p).read_bytes(),object_pairs_hook=pairs,parse_constant=invalid))

def encoded(v):return (json.dumps(pack(v),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def write(p,v):
    raw=encoded(v)
    if len(raw)>8388608:raise ValueError('8MiB report cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)

def checked(expected):
    if sha(HERE/'freeze.json')!=expected:raise ValueError('external freeze mismatch')
    for base,files in ((HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])):
        for n,h in files.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or not p.resolve().is_relative_to(base):raise ValueError('unconfined source')
            if sha(p)!=h:raise ValueError('changed bound source: '+n)
    return load(HERE/'protocol.json')
