"""Strict identities and accepted source intervals; no phase-field numerics."""
from fractions import Fraction as Q
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/surface-energy/1.0.0'
PINS = {
    'successors/zero-gradient-v1/results/study.json': 'a4b70fa109da6fcfd98bdff3fae40bdbb9de100108e639d92f4bee2796f348db',
    'successors/zero-gradient-v1/audit-correction-v1.0.1/results/audit.json': '059240edecf296282dd72a24a00b9c13c1e9429184a550e4570483ad69d51afa',
    'successors/regular-solution-v1/results/study.json': 'ff48c44a5a90732f745f02b4dbd42c2797f1478540eb9e8ab0116b0d1ea49153'}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def decode(raw):
    def pairs(items):
        d = {}
        for k, v in items:
            if k in d:
                raise ValueError('duplicate JSON key')
            d[k] = v
        return d
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda v: (_ for _ in ()).throw(ValueError(v)))


def load(path):
    return decode(Path(path).read_bytes())


def pack(v):
    if isinstance(v, Q):
        return str(v)
    if isinstance(v, dict):
        return {k: pack(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return list(map(pack, v))
    return v


def fractions(v):
    if isinstance(v, dict):
        return Q(v['$q']) if set(v) == {'$q'} else {k: fractions(x) for k, x in v.items()}
    return list(map(fractions, v)) if isinstance(v, list) else v


def encoded(v):
    return (json.dumps(pack(v), sort_keys=True, separators=(',', ':'), allow_nan=False)+'\n').encode()


def write(path, v):
    raw = encoded(v)
    assert len(raw) <= 4194304
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(raw)


def module(label, path):
    spec = importlib.util.spec_from_file_location(label, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def checked(pin):
    assert sha(HERE / 'freeze.json') == pin
    for base, files in [(HERE, load(HERE / 'freeze.json')['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, h in files.items():
            n = Path(name)
            path = base / n
            assert not n.is_absolute() and '..' not in n.parts and not path.is_symlink() and path.resolve().is_relative_to(base)
            assert sha(path) == h, name
    return load(HERE / 'protocol.json')


def cohort():
    for n, h in PINS.items():
        assert sha(OWNER / n) == h
    zero = load(OWNER / 'successors/zero-gradient-v1/results/study.json')
    accepted = load(OWNER / 'successors/zero-gradient-v1/audit-correction-v1.0.1/results/audit.json')
    assert zero['status'] == accepted['status'] == 'PASS' and accepted['study_sha256'] == PINS['successors/zero-gradient-v1/results/study.json']
    assert load(OWNER / 'successors/zero-gradient-v1/results/audit.json')['status'] == 'FAIL'
    bulk = fractions(load(OWNER / 'successors/regular-solution-v1/results/study.json'))
    centers = {str(x['w']): x['homogeneous_free_energy'] for x in bulk['states'] if x['x'] == Q(1, 2)}
    profiles = []
    for r in bulk['profiles']:
        if r['w'] <= 2:
            continue
        fa = r['minimum_certificate']['minimum_free_energy']
        center = centers[str(r['w'])]
        profiles.append({'w': str(r['w']), 'a': list(map(str, r['binodal'][0])), 'minimum': list(map(str, fa)),
            'barrier': [str(center[0]-fa[1]), str(center[1]-fa[0])]})
    assert len(zero['views']) == 147 and len(profiles) == 4
    return {'views': zero['views'], 'profiles': profiles, 'source_states_sha256': zero['source_states_sha256'],
        'parent_proofs_reused': True, 'parent_proofs_globally_recomputed': False}


def container(index, obj, mode):
    path = HERE / 'results/integrands' / f'{index}.json.gz'
    raw = encoded(obj)
    assert len(raw) <= 1048576
    if mode == 'capture':
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('xb') as f:
            f.write(gzip.compress(raw, compresslevel=9, mtime=0))
    binding = {'path': str(path.relative_to(HERE)), 'canonical_sha256': hashlib.sha256(raw).hexdigest(), 'canonical_bytes': len(raw),
        'gzip_sha256': sha(path), 'gzip_bytes': path.stat().st_size}
    assert encoded(read(binding)) == raw
    return binding


def read(binding):
    n = Path(binding['path'])
    path = HERE / n
    assert not n.is_absolute() and '..' not in n.parts and not path.is_symlink() and path.resolve().is_relative_to(HERE)
    assert sha(path) == binding['gzip_sha256'] and path.stat().st_size == binding['gzip_bytes']
    with gzip.open(path, 'rb') as f:
        raw = f.read(1048577)
    assert len(raw) == binding['canonical_bytes'] <= 1048576 and hashlib.sha256(raw).hexdigest() == binding['canonical_sha256']
    obj = decode(raw)
    assert encoded(obj) == raw
    return obj
