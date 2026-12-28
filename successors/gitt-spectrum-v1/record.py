"""Pinned GITT sources and reused numerical engines,without copied source trees."""
from contextlib import contextmanager
from fractions import Fraction as F
from functools import lru_cache
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER/'successors/gitt-shape-v1'
VERSION = 'en02/gitt-spectrum/1.0.0'
PINS = {'freeze.json': '91870f44923e184858e4a2bfdd037e6f2ef443f7f5a0753b93f3207f989b84d7',
        'results/study.json': '528bb47139f52624659ebd74e8c4f3b5b5dcbdb4c6e3e64f559e12b694364181',
        'results/audit.json': '1a45491121d379a3399fdaba2afd8d353243ccb2eef7fa2fb09b427c91a8c739'}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def pack(v):
    if isinstance(v, F):
        return str(v)
    if isinstance(v, dict):
        return {k: pack(x) for k, x in v.items()}
    return list(map(pack, v)) if isinstance(v, (list, tuple)) else v

def load(path):
    def unique(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate JSON key')
            out[k] = v
        return out
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique,
                      parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))

def encoded(v):
    return (json.dumps(pack(v), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()

def digest(v):
    return hashlib.sha256(encoded(v)).hexdigest()

def write(path, v):
    raw = encoded(v)
    assert len(raw) <= 8388608
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)

def compress(raw):
    assert len(raw) <= 33554432
    out = io.BytesIO()
    with gzip.GzipFile(filename='', mode='wb', fileobj=out, compresslevel=9, mtime=0) as f:
        f.write(raw)
    value = out.getvalue()
    assert len(value) <= 8388608
    return value

def tape(path):
    assert path.stat().st_size <= 8388608
    with gzip.open(path, 'rb') as f:
        raw = f.read(33554433)
    assert len(raw) <= 33554432 and compress(raw) == path.read_bytes()
    return raw

def module(label, path):
    s = importlib.util.spec_from_file_location(label, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m

@contextmanager
def aliases(values):
    previous = {k: sys.modules.get(k) for k in values}
    sys.modules.update(values)
    try:
        yield
    finally:
        for k, v in previous.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v

def source(secondary=False):
    old = module('_gs_shape_record', PARENT/'record.py')
    with aliases({'record': old}):
        reader = module('_gs_shape_reader', PARENT/('audit.py' if secondary else 'intake.py'))
        p = old.load(PARENT/'protocol.json')
        return reader.read_source(p) if secondary else reader.read(p)

def shape_auditor():
    old = module('_gs_shape_audit_record', PARENT/'record.py')
    with aliases({'record': old}):
        return module('_gs_shape_auditor', PARENT/'audit.py')

@lru_cache(maxsize=2)
def numerical(secondary=False):
    path = OWNER/'successors/normalized-spectrum-v1'
    old = module('_gs_normalized_record', path/'record.py')
    with aliases({'record': old}):
        if secondary:
            return module('_gs_positive_series', path/'audit.py')
        inherited = module('_gs_inherited_numerical', path/'inherited.py')
        with aliases({'inherited': inherited}):
            return module('_gs_normalized_proposals', path/'kernel.py')

def parent():
    for n, h in PINS.items():
        assert sha(PARENT/n) == h
    d = load(PARENT/'results/study.json')
    a = load(PARENT/'results/audit.json')
    assert d['status'] == a['status'] == 'PASS' and a['study_sha256'] == PINS['results/study.json']
    assert d['counts']['rest_runs'] == 190 and d['counts']['rest_samples'] == 159596
    return d

def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, bindings in [(HERE, load(HERE/'freeze.json')['files_sha256']),
                           (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for n, h in bindings.items():
            path = base/n
            assert not Path(n).is_absolute() and '..' not in Path(n).parts and not path.is_symlink()
            assert path.resolve().is_relative_to(base) and sha(path) == h, n
    return load(HERE/'protocol.json')
