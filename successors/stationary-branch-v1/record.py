"""Strict JSON, exclusive records and explicit frozen-source checks."""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/stationary-branch/1.0.0'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError('duplicate JSON key')
            out[key] = value
        return out
    return json.loads(Path(path).read_bytes(), object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def pack(obj):
    if isinstance(obj, Q):
        return str(obj)
    if isinstance(obj, dict):
        return {k: pack(v) for k, v in obj.items()}
    if isinstance(obj, (tuple, list)):
        return [pack(v) for v in obj]
    return obj


def encoded(obj):
    return (json.dumps(pack(obj), sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def write(path, obj):
    raw = encoded(obj)
    if len(raw) > 4194304:
        raise ValueError('4 MiB report cap')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE / 'freeze.json') != pin:
        raise ValueError('external freeze pin')
    for base, mapping in [(HERE, load(HERE / 'freeze.json')['files_sha256']),
                          (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, digest in mapping.items():
            path = base / name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path) != digest:
                raise ValueError('frozen source/path: ' + name)
    inputs = load(HERE / 'inputs.json')
    parent = load(OWNER / 'successors/finite-gradient-v1/inputs.json')
    if inputs['interaction_w'] != parent['interaction_w'] or inputs['amplitudes'][:4] != parent['center_cosine_amplitudes']:
        raise ValueError('inherited authored cards')
    return load(HERE / 'protocol.json')
