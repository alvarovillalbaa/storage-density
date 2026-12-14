"""Strict pinned source intake; no existing numerical driver imported."""
import csv
from fractions import Fraction as Q
import hashlib
import io
import json
from pathlib import Path
import re
HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];PARENT=OWNER/'successors/ocv-relaxation-v1';VERSION='en02/passive-relaxation/1.0.0'
NUMBER=re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z')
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
    if isinstance(x,Q):return str(x)
    if isinstance(x,dict):return {k:pack(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [pack(v) for v in x]
    return x
def encoded(x):return (json.dumps(pack(x),sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def digest(x):return hashlib.sha256(encoded(x)).hexdigest()


def write(p,obj):
    b=encoded(obj)
    if len(b)>4194304:raise ValueError('4MiB report cap')
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)


def source_pins():
    acquired=load(PARENT/'acquisition.json');discovery=load(PARENT/'source-discovery.json');tree={e['path']:e for e in discovery['git_tree']['tree']}
    assert acquired['status']=='PASS' and acquired['selected_blob_fetches']==7 and acquired['commit']==discovery['commit']
    assert not discovery['git_tree']['truncated'] and discovery['git_tree']['sha']==discovery['commit']['tree']
    for r in acquired['rows']:
        p=PARENT/r['local_path'];raw=p.read_bytes();assert p.parent==PARENT/'raw' and not p.is_symlink()
        assert len(raw)==r['bytes'] and sha(p)==r['sha256']
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==r['git_blob_sha1']==tree[r['source_path']]['sha']
    parent=load(PARENT/'results/study.json');audit=load(PARENT/'results/audit.json')
    assert parent['status']==audit['status']=='PASS' and audit['study_sha256']==sha(PARENT/'results/study.json')
    return parent


def source():
    parent=source_pins();old={t['id']:t for t in parent['traces']};inp=load(PARENT/'inputs.json');traces=[]
    for spec in inp['files']:
        reader=csv.reader(io.StringIO((PARENT/spec['path']).read_text()));header=next(reader);rows=list(reader)
        assert header[0]=='Timestamp [h]' and len(header)==len(spec['SOC_nominal_percent'])+1 and len(rows)==1441
        assert all(len(r)==len(header) and all(NUMBER.fullmatch(v) for v in r) for r in rows)
        values=[list(map(Q,r)) for r in rows];times=[r[0] for r in values]
        assert times[0]==0 and times[-1]==24 and all(a<b for a,b in zip(times,times[1:]))
        for j,column in enumerate(header[1:],1):
            m=re.fullmatch(re.escape(spec['battery'])+r'_OCV_V_([0-9]+)-SOC',column);assert m
            soc=int(m.group(1));assert soc in spec['SOC_nominal_percent'];volts=[r[j] for r in values];name=spec['id']+':SOC:'+str(soc)
            h=digest(list(zip(times,volts)));assert h==old[name]['canonical_time_voltage_sha256'] and all(v>0 for v in volts)
            traces.append({'id':name,'file_id':spec['id'],'battery':spec['battery'],'conditioning':spec['conditioning'],'SOC_nominal_percent':soc,
                'source_column':column,'source_sha256':sha(PARENT/spec['path']),'canonical_time_voltage_sha256':h,'times':times,'voltages':volts})
    assert len(traces)==len(old)==18 and {t['id'] for t in traces}==set(old)
    return traces


def checked(pin):
    if sha(HERE/'freeze.json')!=pin:raise ValueError('external freeze')
    for base,mapping in [(HERE,load(HERE/'freeze.json')['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for n,h in mapping.items():
            p=base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p)!=h:raise ValueError('frozen source/path:'+n)
    return load(HERE/'protocol.json')
