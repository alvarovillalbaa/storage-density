"""Strict immutable algebraic-source records;exclusive bounded outcomes."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];PARENT=OWNER/'successors/marginal-quartic-v1';VERSION='en02/zero-quartic-sixth/1.0.0'
def digest(raw):return hashlib.sha256(raw).hexdigest()
def sha(p):return digest(Path(p).read_bytes())
def decode(raw):
    def unique(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def load(p):return decode(Path(p).read_bytes())
def pack(v):
    if isinstance(v,Q):return str(v)
    if isinstance(v,dict):return {k:pack(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)):return [pack(x) for x in v]
    return v
def encoded(v):return (json.dumps(pack(v),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def write(p,v):
    raw=encoded(v);assert len(raw)<=4194304,'report cap';p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
def checked(pin):
    assert sha(HERE/'freeze.json')==pin,'external freeze pin'
    for base,files in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in files.items():
            p=base/n;assert not Path(n).is_absolute() and '..' not in Path(n).parts and not p.is_symlink() and p.resolve().is_relative_to(base) and sha(p)==h,n
    b=load(HERE/'source-binding.json')
    for name,key in [('freeze.json','parent_freeze_sha256'),('results/study.json','parent_study_sha256'),('results/audit.json','parent_audit_sha256')]:assert sha(PARENT/name)==b[key]
    return load(HERE/'protocol.json')
def cohort():
    source=load(PARENT/'results/study.json');audit=load(PARENT/'results/audit.json')
    assert source['status']==audit['status']=='PASS' and audit['study_sha256']==sha(PARENT/'results/study.json') and len(source['rows'])==147 and len(source['source_rows'])==1470 and len(source['loci'])==7
    return source
