"""Strict exact records and immutable local scientific admission."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent; OWNER = HERE.parents[1]; VERSION = 'en02/regular-solution/1.0.0'


def pack(x):
    if isinstance(x, Q): return {'$q': str(x)}
    if isinstance(x, dict): return {k: pack(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)): return [pack(v) for v in x]
    return x


def unpack(x):
    if isinstance(x, dict): return Q(x['$q']) if set(x) == {'$q'} else {k: unpack(v) for k, v in x.items()}
    return [unpack(v) for v in x] if isinstance(x, list) else x


def load(path):
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d: raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    return unpack(json.loads(Path(path).read_bytes(), object_pairs_hook=pairs, parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON:'+x))))


def encoded(x): return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def write(path, value):
    raw = encoded(value)
    if len(raw) > 4194304: raise ValueError('4MiB report cap')
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('xb') as f: f.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin: raise ValueError('external freeze mismatch')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for n, h in mapping.items():
            p = base/n
            if Path(n).is_absolute() or '..' in Path(n).parts or p.is_symlink() or not p.resolve().is_relative_to(base) or sha(p) != h: raise ValueError('bound source drift/path:'+n)
    return load(HERE/'protocol.json')
