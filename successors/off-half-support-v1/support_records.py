"""Strict bounded records and external immutable-source pins."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/off-half-support/1.0.0'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(Path(path).read_bytes(),object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
def encoded(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def write(path,obj):
    raw=encoded(obj)
    if len(raw)>4194304:raise ValueError('4MiB report cap')
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze mismatch')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for name,digest in mapping.items():
            path=base/name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path)!=digest:raise ValueError('source mismatch:'+name)
    return load(HERE/'protocol.json')
