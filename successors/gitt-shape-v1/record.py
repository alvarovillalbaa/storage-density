"""Frozen source pins,bounded records,and inherited exact local engines."""
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
STAGE=Path(__file__).resolve().parent;OWNER=STAGE.parents[1];VERSION='en02/gitt-shape/1.0.0'

def load(path):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate key:'+k)
            d[k]=v
        return d
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def encoded(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(obj):return hashlib.sha256(encoded(obj)).hexdigest()
def write(path,obj):
    path=Path(path);raw=encoded(obj)
    if len(raw)>8388608:raise ValueError('report cap')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
def compress(raw):
    if len(raw)>33554432:raise ValueError('raw tape cap')
    out=io.BytesIO()
    with gzip.GzipFile(filename='',mode='wb',fileobj=out,compresslevel=9,mtime=0) as f:f.write(raw)
    value=out.getvalue()
    if len(value)>8388608:raise ValueError('compressed tape cap')
    return value
def tape(path):
    path=Path(path)
    if path.stat().st_size>8388608:raise ValueError('compressed tape cap')
    with gzip.open(path,'rb') as f:raw=f.read(33554433)
    if len(raw)>33554432 or compress(raw)!=path.read_bytes():raise ValueError('canonical bounded tape')
    return raw
def checked(pin):
    if sha(STAGE/'freeze.json')!=pin:raise ValueError('external freeze pin')
    for base,items in [(STAGE,load(STAGE/'freeze.json')['files_sha256']),(OWNER,load(STAGE/'source-binding.json')['owner_files'])]:
        for n,h in items.items():
            path=(base/n).resolve()
            if not path.is_relative_to(base) or sha(path)!=h:raise ValueError('source binding:'+n)
    p=load(STAGE/'protocol.json')
    if p['version']!=VERSION:raise ValueError('version')
    for n,s in p['sources'].items():
        path=(OWNER/s['path']).resolve()
        if not path.is_relative_to(OWNER) or sha(path)!=s['sha256']:raise ValueError('named source:'+n)
    return p
def engine(p,audit=False):
    source=p['sources']['quartet_audit' if audit else 'quartet_primary'];path=OWNER/source['path']
    if sha(path)!=source['sha256']:raise ValueError('local closure engine')
    spec=importlib.util.spec_from_file_location('_gitt_inherited_closure_audit' if audit else '_gitt_inherited_closure_primary',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m.decide if audit else m.feasible
