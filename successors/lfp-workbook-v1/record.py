"""Strict records, bounded logical tape and immutable source bindings."""
from fractions import Fraction as F
import gzip
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/lfp-workbook/1.0.0'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    return json.loads(Path(path).read_bytes(), object_pairs_hook=pairs,
        parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def pack(x):
    if isinstance(x, F):
        return str(x)
    if isinstance(x, dict):
        return {k: pack(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return list(map(pack, x))
    return x


def encoded(x):
    return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def digest(x):
    return hashlib.sha256(encoded(x)).hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(encoded(value))


def tape(raw):
    assert len(raw) <= 8388608
    stream = io.BytesIO()
    with gzip.GzipFile(fileobj=stream, mode='wb', filename='', mtime=0) as f:
        f.write(raw)
    return stream.getvalue()


def checked(pin):
    assert sha(HERE / 'freeze.json') == pin, 'external freeze'
    for base, items in [(HERE, load(HERE / 'freeze.json')['files_sha256']),
            (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, h in items.items():
            p = base / name
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            assert not p.is_symlink() and p.resolve().is_relative_to(base) and sha(p) == h, name
    return load(HERE / 'protocol.json')
