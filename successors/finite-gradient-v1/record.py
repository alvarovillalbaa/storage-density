"""Strict immutable records for authored dimensionless gradient evidence."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/finite-gradient/1.0.0'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(Path(p).read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))


def pack(x):
    if isinstance(x,Q):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [pack(v) for v in x]
    return x


def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def write(p,obj):
    raw=encoded(obj)
    if len(raw)>4194304:raise ValueError('4MiB report cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h:raise ValueError('frozen source/path:'+n)
    assert load(HERE/'inputs.json')['interaction_w']==load(OWNER/'successors/regular-solution-v1/inputs.json')['interaction_w']
    return load(HERE/'protocol.json')
