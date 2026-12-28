"""Strict evidence and externally pinned immutable sources."""
import hashlib
import json
from pathlib import Path

STAGE = Path(__file__).resolve().parent
OWNER = STAGE.parents[1]
VERSION = 'en02/global-energy/1.0.0'


def load(path):
    def unique(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError('duplicate JSON key: '+k)
            result[k] = v
        return result
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique,
                      parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, obj):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(encoded(obj))


def checked(pin):
    if sha(STAGE / 'freeze.json') != pin:
        raise ValueError('external freeze pin mismatch')
    for name, digest in load(STAGE / 'freeze.json')['files_sha256'].items():
        path = (STAGE / name).resolve()
        if not path.is_relative_to(STAGE) or sha(path) != digest:
            raise ValueError('frozen source mismatch: '+name)
    for name, digest in load(STAGE / 'source-binding.json')['owner_files'].items():
        path = (OWNER / name).resolve()
        if not path.is_relative_to(OWNER) or sha(path) != digest:
            raise ValueError('owner source mismatch: '+name)
    protocol = load(STAGE / 'protocol.json')
    if protocol['version'] != VERSION:
        raise ValueError('version mismatch')
    return protocol
