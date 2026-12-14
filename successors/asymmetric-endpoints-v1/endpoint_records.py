"""Strict records; compressed trial payloads retain every registered slot."""
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/asymmetric-endpoints/1.0.0';PARENT=OWNER/'successors/cosine-transition-v1';LINEAR=OWNER/'successors/off-half-competitors-v1'
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(raw):return hashlib.sha256(raw).hexdigest()
def decode(raw):
    def unique(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def load(path):return decode(Path(path).read_bytes())
def encoded(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def write(path,obj):
    raw=encoded(obj)
    if len(raw)>4194304:raise ValueError('report cap')
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
def write_trials(path,raw):
    if len(raw)>67108864:raise ValueError('trial payload cap')
    stream=io.BytesIO()
    with gzip.GzipFile(fileobj=stream,mode='wb',filename='',mtime=0) as f:f.write(raw)
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(stream.getvalue())
def read_trials(path):
    with gzip.open(path,'rb') as f:raw=f.read(67108865)
    if len(raw)>67108864:raise ValueError('trial payload cap')
    return raw,decode(raw)
def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,files in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in files.items():
            path=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path)!=h:raise ValueError('source mismatch:'+n)
    return load(HERE/'protocol.json')
