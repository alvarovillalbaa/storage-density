"""Exclusive records,confined source binding and pinned parent certificates."""
from fractions import Fraction as Q
import gzip
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent; OWNER=HERE.parents[1]; PARENT=OWNER/'successors/positive-spectrum-v1'; VERSION='en02/intercept-cap/1.0.0'
PINS={'freeze.json':'ac664266c3fe01931f628857945053eb505934d04558b167c0d27b8dc7747296',
 'results/study.json':'1801a70918adbcd5fcc8679cb092944a37abfc838f847f793c5bc377ada2a006',
 'results/audit.json':'240efdc137e6501618a43aa2441e60ac494860c5c41ab2419be1f45deceb5eae',
 'results/basis.json.gz':'a906e840b70f6680eb2bce876c9febaa06939297dfbcfd439a25ac9f4379064b',
 'inputs.json':'7771178aad1b618256f5f63e71adc0aa06662b29104d97fd43d81fcfbd033d8c',
 'sources.py':'6fd14eddf211e052cdcbdaf52fecb8032c3299237110ff5181f8ed46e6d3287f',
 'record.py':'6ac69179af08b09be02dee2d15a18eaf268dedd374c1f28d7167d6b7afed2212'}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(x):
    if isinstance(x,Q): return str(x)
    if isinstance(x,dict): return {k:pack(v) for k,v in x.items()}
    return [pack(v) for v in x] if isinstance(x,(tuple,list)) else x
def encoded(x): return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def digest(x): return hashlib.sha256(encoded(x)).hexdigest()
def decode(raw):
    def unique(items):
        out={}
        for k,v in items:
            if k in out: raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def load(p): return decode(p.read_bytes())
def write(p,x):
    raw=encoded(x)
    if len(raw)>4194304: raise ValueError('4MiB record cap')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as stream: stream.write(raw)
def parent():
    for n,h in PINS.items():
        if sha(PARENT/n)!=h: raise ValueError('parent identity:'+n)
    s,a=load(PARENT/'results/study.json'),load(PARENT/'results/audit.json')
    if s['status']!=a['status'] or s['status']!='PASS' or a['study_sha256']!=PINS['results/study.json'] or a['summary']!=s['counts']: raise ValueError('parent audit binding')
    b=s['basis']; path=PARENT/b['path']
    if b['path']!='results/basis.json.gz' or sha(path)!=b['gzip_sha256'] or path.stat().st_size!=b['gzip_bytes']: raise ValueError('parent basis container')
    with gzip.open(path,'rb') as stream: raw=stream.read(1048577)
    if len(raw)!=b['canonical_bytes'] or len(raw)>1048576 or hashlib.sha256(raw).hexdigest()!=b['canonical_sha256']: raise ValueError('parent canonical basis')
    tape=decode(raw)
    if encoded(tape)!=raw: raise ValueError('noncanonical parent tape')
    return s,load(PARENT/'inputs.json'),{g['relative_times_sha256']:g for g in tape}
def checked(pin):
    if sha(HERE/'freeze.json')!=pin: raise ValueError('external freeze identity')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h: raise ValueError('bound source/path:'+n)
    return load(HERE/'protocol.json')
