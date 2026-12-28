"""Strict compact records and bounded exclusive continuum-cover tape."""
from fractions import Fraction as F
import gzip
import hashlib
import json
from pathlib import Path
STAGE=Path(__file__).resolve().parent
OWNER=STAGE.parents[1]
VERSION='en02/continuum-dual/1.0.0'


def pack(x):
    if isinstance(x,F):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    return [pack(v) for v in x] if isinstance(x,(list,tuple)) else x


def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(encoded(x)).hexdigest()


def decode(raw):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key:'+k)
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))


def load(p):return decode(Path(p).read_bytes())


def write(p,obj):
    raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('report resource cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)


def checked(pin):
    if sha(STAGE/'freeze.json')!=pin:raise ValueError('external freeze pin')
    for base,m in [(STAGE,load(STAGE/'freeze.json')['files_sha256']),(OWNER,load(STAGE/'source-binding.json')['owner_files'])]:
        for name,h in m.items():
            p=(base/name).resolve()
            if Path(name).is_absolute() or '..' in Path(name).parts or not p.is_relative_to(base) or sha(p)!=h:raise ValueError('frozen bytes:'+name)
    p=load(STAGE/'protocol.json')
    if p['version']!=VERSION:raise ValueError('version')
    return p


def covers(value,mode,p):
    raw=encoded(value);path=STAGE/'results/covers.json.gz'
    if len(raw)>p['maximum_canonical_cover_bytes']:raise ValueError('canonical cover cap')
    if mode=='capture':
        data=gzip.compress(raw,mtime=0)
        if len(data)>p['maximum_compressed_cover_bytes']:raise ValueError('compressed cover cap')
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f:f.write(data)
    else:
        with gzip.open(path,'rb') as f:old=f.read(p['maximum_canonical_cover_bytes']+1)
        if old!=raw:raise ValueError('logical cover replay')
    return {'path':'results/covers.json.gz','canonical_bytes':len(raw),'canonical_sha256':hashlib.sha256(raw).hexdigest(),'gzip_bytes':path.stat().st_size,'gzip_sha256':sha(path)}


def read_covers(binding,p):
    if binding['path']!='results/covers.json.gz':raise ValueError('cover path')
    path=STAGE/binding['path']
    if sha(path)!=binding['gzip_sha256'] or path.stat().st_size!=binding['gzip_bytes']:raise ValueError('compressed cover binding')
    with gzip.open(path,'rb') as f:raw=f.read(p['maximum_canonical_cover_bytes']+1)
    if len(raw)>p['maximum_canonical_cover_bytes'] or len(raw)!=binding['canonical_bytes'] or hashlib.sha256(raw).hexdigest()!=binding['canonical_sha256']:raise ValueError('canonical cover binding')
    value=decode(raw)
    if encoded(value)!=raw:raise ValueError('canonical cover encoding')
    return value
