"""Strict exclusive records and complete in-place source-integrand admission."""
from fractions import Fraction as Q
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent/'surface-energy-v1'
VERSION = 'en02/interface-profile/1.0.0'
PINS = {'freeze.json': '8d5844a9704c8ad6e1324a58d21b32044f5f3d58ea2dcedba704da1ace0a4d04',
    'results/study.json': '431c54bcb3c9e6179a3b3518757b4354fd65bc320abfff59342743c2c4540254',
    'results/audit.json': '5e99dd19711a4f6d2297d5c57898e181b73c3c2a833590edb0f43d4ab51b40f9'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode(raw):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError('duplicate JSON key')
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def load(path):
    return decode(Path(path).read_bytes())


def pack(value):
    if isinstance(value, Q):
        return str(value)
    if isinstance(value, dict):
        return {k: pack(v) for k, v in value.items()}
    return [pack(v) for v in value] if isinstance(value, (list, tuple)) else value


def encoded(value):
    return (json.dumps(pack(value), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def write(path, value):
    raw = encoded(value)
    if len(raw) > 4194304:
        raise ValueError('4MiB record cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def source_metadata():
    for name, digest in PINS.items():
        if len(digest) != 64 or sha(PARENT/name) != digest:
            raise ValueError('accepted source identity:'+name)
    study, audit = load(PARENT/'results/study.json'), load(PARENT/'results/audit.json')
    if study['status'] != 'PASS' or audit['status'] != 'PASS' or audit['study_sha256'] != PINS['results/study.json']:
        raise ValueError('unaccepted source outcome')
    assert len(study['profiles']) == 4 and len(study['views']) == 147 and len(study['finite_roles']) == 180
    assert load(PARENT/'protocol.json')['quadrature_cells_per_half'] == 1024
    return study


def body(profile):
    binding = profile['integrand_binding']
    relative = Path(binding['path'])
    path = PARENT/relative
    if relative.is_absolute() or '..' in relative.parts or path.is_symlink() or not path.resolve().is_relative_to(PARENT):
        raise ValueError('source integrand path')
    if sha(path) != binding['gzip_sha256'] or path.stat().st_size != binding['gzip_bytes']:
        raise ValueError('source integrand container identity')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(1048577)
    if len(raw) != binding['canonical_bytes'] or len(raw) > 1048576 or hashlib.sha256(raw).hexdigest() != binding['canonical_sha256']:
        raise ValueError('source integrand canonical identity')
    obj = decode(raw)
    if encoded(obj) != raw or obj['w'] != profile['w'] or len(obj['nodes']) != 2049:
        raise ValueError('complete canonical integrand shape')
    return obj


def arithmetic():
    name = '_interface_source_integer_arithmetic'
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, PARENT/'audit.py')
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
    return sys.modules[name]


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']),
                          (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, digest in mapping.items():
            path = base/name
            if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base) or sha(path) != digest:
                raise ValueError('bound source/path:'+name)
    source_metadata()
    return load(HERE/'protocol.json')
