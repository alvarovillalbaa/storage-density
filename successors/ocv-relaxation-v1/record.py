"""Strict source-bound records; exact connector blobs and Git-tree membership."""
import hashlib
import json
from pathlib import Path
from fractions import Fraction

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/ocv-relaxation/1.0.0'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(Path(path).read_bytes(),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))


def pack(x):
    if isinstance(x,Fraction):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [pack(v) for v in x]
    return x


def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def write(path,obj):
    raw=encoded(obj)
    if len(raw)>2097152:raise ValueError('bounded report')
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)


def tree_chain():
    discovery=load(HERE/'source-discovery.json');tree=discovery['git_tree'];entries=tree['tree']
    if tree['truncated'] or tree['sha']!=discovery['commit']['tree']:raise ValueError('complete reported Git tree')
    checks=[]
    for parent in ['', 'ocv-relaxation-24h', 'ocv-relaxation-24h/csv']:
        prefix=parent+'/' if parent else '';children=[]
        for entry in entries:
            if not entry['path'].startswith(prefix):continue
            name=entry['path'][len(prefix):]
            if not name or '/' in name:continue
            children.append((name,entry))
        children.sort(key=lambda item:(item[0]+('/' if item[1]['type']=='tree' else '')).encode())
        body=b''.join(e['mode'].lstrip('0').encode()+b' '+n.encode()+b'\0'+bytes.fromhex(e['sha']) for n,e in children)
        calculated=hashlib.sha1(b'tree '+str(len(body)).encode()+b'\0'+body).hexdigest()
        expected=tree['sha'] if not parent else next(e['sha'] for e in entries if e['path']==parent)
        if calculated!=expected:raise ValueError('Git tree reconstruction:'+parent)
        checks.append({'path':parent or '.', 'sha1':calculated,'children':len(children)})
    return checks


def acquired():
    d=load(HERE/'acquisition.json');discovery=load(HERE/'source-discovery.json');entries={e['path']:e for e in discovery['git_tree']['tree']}
    if d['status']!='PASS' or d['selected_blob_fetches']!=7 or d['commit']!=discovery['commit']:raise ValueError('source acquisition')
    for r in d['rows']:
        p=HERE/r['local_path'];raw=p.read_bytes();git=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        if p.is_symlink() or p.parent!=HERE/'raw' or sha(p)!=r['sha256'] or len(raw)!=r['bytes'] or git!=r['git_blob_sha1'] or git!=entries[r['source_path']]['sha']:
            raise ValueError('source Git blob:'+r['source_path'])
    tree_chain();return d


def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,files in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in files.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h:raise ValueError('frozen source/path:'+n)
    return acquired()
