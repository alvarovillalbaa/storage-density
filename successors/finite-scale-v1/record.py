"""Bounded canonical period evidence and unchanged finite-wall source admission."""
from fractions import Fraction as Q
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = OWNER/'successors/finite-wall-v1'
VERSION = 'en02/finite-scale/1.0.0'
PINS = {'freeze.json': '916f5d8b46117be7d9778e3a604d0fc341c70683c62d3d28395d2de7c08781f7',
    'results/study.json': '149387e2a598acc47e4c9eae4f08c82f6a7ac79514aabb5d5584fe9af9941441',
    'results/audit.json': '955cbea27e9fa9b4e5403a92346e9dc7737e23248a4cc7cdff8640e2373c0ce6'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def pack(x):
    if isinstance(x, Q):
        return str(x)
    if isinstance(x, dict):
        return {k: pack(v) for k, v in x.items()}
    return [pack(v) for v in x] if isinstance(x, (list, tuple)) else x


def encoded(x):
    return (json.dumps(pack(x), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def digest(x):
    return hashlib.sha256(encoded(x)).hexdigest()


def decode(raw):
    def unique(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate key')
            out[k] = v
        return out
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))


def load(path):
    return decode(Path(path).read_bytes())


def write(path, value):
    raw = encoded(value)
    assert len(raw) <= 8388608
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def child(base, name):
    path = base/name
    assert not Path(name).is_absolute() and '..' not in Path(name).parts
    assert not path.is_symlink() and path.resolve().is_relative_to(base)
    return path


def module(label, path):
    if label not in sys.modules:
        spec = importlib.util.spec_from_file_location(label, path)
        value = importlib.util.module_from_spec(spec)
        sys.modules[label] = value
        spec.loader.exec_module(value)
    return sys.modules[label]


def source():
    for name, pin in PINS.items():
        assert len(pin) == 64 and sha(child(PARENT, name)) == pin, name
    parent_record = module('_finite_scale_parent_record', PARENT/'record.py')
    parent_record.checked(PINS['freeze.json'])
    _, _, _, branch, reflection, states = parent_record.source()
    result, proof = load(PARENT/'results/study.json'), load(PARENT/'results/audit.json')
    assert result['status'] == proof['status'] == 'PASS' and proof['study_sha256'] == PINS['results/study.json']
    assert len(result['roles']) == 60 and len(result['old_quantile_roles']) == 126 and len(branch['cards']) == 42
    assert sum(x['endpoint'] is not None for x in result['roles']) == 48
    assert result['old_stationary_cards_sha256'] == digest(branch['cards'])
    assert result['source_views_sha256'] == digest(states['views']) and result['source_states_sha256'] == digest(states['source_states'])
    return result, branch, reflection, states


def integer():
    return module('_finite_scale_shared_integer_primitives', OWNER/'successors/surface-energy-v1/audit.py')


def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, expected in mapping.items():
            assert sha(child(base, name)) == expected, name
    p = load(HERE/'protocol.json')
    assert p['version'] == VERSION and p['period_jobs'] == 67 and p['finite_source_roles'] == 48
    assert p['local_relative_period_target'] == '1/100000' and p['maximum_width_relative_enclosure'] == '1/10000'
    assert p['initial_cells'] == 16 and p['maximum_depth'] == 24 and p['maximum_cells_per_job'] == 32768
    assert p['physical_validation'] is False and p['new_measurements'] == 0 and p['operating_authority'] == 'none'
    return p


def tape(value, mode):
    raw = encoded(value)
    assert len(raw) <= 67108864
    path = HERE/'results/tape.json.gz'
    if mode == 'capture':
        compressed = gzip.compress(raw, mtime=0)
        assert len(compressed) <= 12582912
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as stream:
            stream.write(compressed)
    else:
        assert not path.is_symlink() and path.resolve().is_relative_to(HERE)
        with gzip.open(path, 'rb') as stream:
            assert stream.read(67108865) == raw
    return {'path': 'results/tape.json.gz', 'canonical_bytes': len(raw), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
        'gzip_bytes': path.stat().st_size, 'gzip_sha256': sha(path)}


def read_tape(binding):
    assert binding['path'] == 'results/tape.json.gz'
    path = child(HERE, binding['path'])
    assert path.stat().st_size == binding['gzip_bytes'] <= 12582912 and sha(path) == binding['gzip_sha256']
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(67108865)
    assert len(raw) == binding['canonical_bytes'] <= 67108864 and hashlib.sha256(raw).hexdigest() == binding['canonical_sha256']
    obj = decode(raw)
    assert raw == encoded(obj)
    return obj
