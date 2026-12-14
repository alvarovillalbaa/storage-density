"""Exclusive strict scientific records, confined source bindings."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/sensor-affinity/1.0.0'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pack(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {k: pack(v) for k, v in value.items()}
    return [pack(v) for v in value] if isinstance(value, (list, tuple)) else value


def encoded(value):
    return (json.dumps(pack(value), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def decode(raw):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('duplicate JSON key')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def load(path):
    return decode(path.read_bytes())


def write(path, value):
    raw = encoded(value)
    if len(raw) > 2097152:
        raise ValueError('2MiB record cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']),
                          (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, digest in mapping.items():
            path = base/name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path) != digest:
                raise ValueError('bound source/path:'+name)
    return load(HERE/'protocol.json')
