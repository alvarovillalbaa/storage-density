"""Exclusive strict records and pinned source-only parser reuse."""
from fractions import Fraction as F
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/quartet-moment/1.0.0'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def pack(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, dict):
        return {k: pack(v) for k, v in x.items()}
    return [pack(v) for v in x] if isinstance(x, (tuple, list)) else x


def encoded(x):
    return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def load(p):
    def unique(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate key')
            out[k] = v
        return out
    return json.loads(Path(p).read_bytes(), object_pairs_hook=unique, parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def write(p, x):
    data = encoded(x)
    if len(data) > 4194304:
        raise ValueError('4MiB report cap')
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f:
        f.write(data)


def checked(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for n, h in mapping.items():
            p = base / n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p) != h:
                raise ValueError('frozen source/path:' + n)
    return load(HERE / 'protocol.json')


def sources(audit=False):
    p = OWNER / 'successors/positive-spectrum-v1/sources.py'
    if sha(p) != '6fd14eddf211e052cdcbdaf52fecb8032c3299237110ff5181f8ed46e6d3287f':
        raise ValueError('source-only reader identity')
    spec = importlib.util.spec_from_file_location('_qm_sources', p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return (mod.secondary() if audit else mod.primary()).source()


def shape():
    p = OWNER / 'successors/passive-relaxation-v1/results/study.json'
    if sha(p) != 'c2ffce82c517500526d8c52fdf2dd6e6e8036d8bd1198e75a20f08275250cdbd':
        raise ValueError('old shape identity')
    return load(p)
