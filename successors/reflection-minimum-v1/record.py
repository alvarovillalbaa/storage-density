"""Strict immutable records and the complete unchanged stationary/source cohorts."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/reflection-minimum/1.0.0'
PINS={
 'successors/stationary-branch-v1/freeze.json':'0fa9449597bc84d6408c87904f143f64a94addcde33487808dc5dda8969ad182',
 'successors/stationary-branch-v1/results/study.json':'5dd1149946cb4c0bd2310a111977348397d06ec205bf5716e7eb2c945bfcfdc3',
 'successors/stationary-branch-v1/results/audit.json':'6685d1345c4466088224bb56b98cd0f5da5b79e6c7cd90dfeb3e95230c3ade0e',
 'successors/coupled-entropy-v1/results/study.json':'d1244a58a39073f5d2f9bfa67b960ae155f4180e12539e2face2aa24b7060286',
 'successors/coupled-entropy-v1/results/audit.json':'e91dc2c2e913f4ed23c8cb6630f292433c7530c117c5a37a8d72830b3bee6cf4'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pack(x):
    if isinstance(x,Q):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    return [pack(v) for v in x] if isinstance(x,(tuple,list)) else x
def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def digest(x):return hashlib.sha256(encoded(x)).hexdigest()
def decode(raw):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
def load(p):return decode(p.read_bytes())
def write(p,obj):
    raw=encoded(obj)
    if len(raw)>4194304:raise ValueError('4MiB report cap')
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
def parents():
    for n,h in PINS.items():
        if sha(OWNER/n)!=h:raise ValueError('parent identity:'+n)
    branch=load(OWNER/'successors/stationary-branch-v1/results/study.json');ba=load(OWNER/'successors/stationary-branch-v1/results/audit.json')
    source=load(OWNER/'successors/coupled-entropy-v1/results/study.json');sa=load(OWNER/'successors/coupled-entropy-v1/results/audit.json')
    if ba['status']!='PASS' or source['status']!=sa['status'] or sa['status']!='PASS' or ba['study_sha256']!=PINS['successors/stationary-branch-v1/results/study.json'] or sa['study_sha256']!=PINS['successors/coupled-entropy-v1/results/study.json']:raise ValueError('accepted source audits')
    if len(branch['cards'])!=42 or len(source['views'])!=147 or len(source['source_states'])!=1470:raise ValueError('complete source cohorts')
    return branch,source
def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze identity')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            path=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path)!=h:raise ValueError('source/path identity:'+n)
    return load(HERE/'protocol.json')
