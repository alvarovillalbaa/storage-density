"""Strict bounded records and hash-bound sources for zero-gradient theory."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent; OWNER=HERE.parents[1]; VERSION='en02/zero-gradient/1.0.0'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def encoded(obj): return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def load(path):
    def unique(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def fractions(obj):
    if isinstance(obj,dict): return Q(obj['$q']) if set(obj)=={'$q'} else {k:fractions(v) for k,v in obj.items()}
    return [fractions(v) for v in obj] if isinstance(obj,list) else obj
def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>2097152: raise ValueError('2MiB report cap')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream: stream.write(raw)
def checked(pin):
    if sha(HERE/'freeze.json')!=pin: raise ValueError('external freeze differs')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for name,h in mapping.items():
            p=Path(name); target=base/p
            if p.is_absolute() or '..' in p.parts or target.is_symlink() or not target.resolve().is_relative_to(base) or sha(target)!=h:
                raise ValueError('source identity/path differs:'+name)
    return load(HERE/'protocol.json')
def sources():
    parent=load(OWNER/'successors/gradient-thresholds-v1/results/study.json')
    bulk=fractions(load(OWNER/'successors/regular-solution-v1/results/study.json'))
    if parent['status']!='PASS' or bulk['status']!='PASS' or len(parent['views'])!=147 or len(parent['source_rows'])!=1470:
        raise ValueError('source cohort differs')
    return parent,bulk
