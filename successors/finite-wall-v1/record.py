"""Canonical bounded records and complete in-place wall/branch source admission."""
from fractions import Fraction as Q
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/finite-wall/1.0.0'
PINS = {
    'successors/interface-profile-v1/freeze.json': 'f8a9a633b4ceedf0910a6a01fa3a4a53c438e54aa4935a67090127e766e0124c',
    'successors/interface-profile-v1/results/study.json': '9475c612cb03b82dfc6a2f36818fd7ecc16841ed3c67224d631a73d6016369ca',
    'successors/interface-profile-v1/results/audit.json': 'fa079850cb774fd897f910ac33a510d0be218aca27cff7bf540a8b6064faffa5',
    'successors/reflection-minimum-v1/freeze.json': 'd53b32f343a364108c9152136477d79e67ecd38588f259809fc0da06a2f05341',
    'successors/reflection-minimum-v1/results/study.json': '8248a1545a1ba0c8c3594c591a42a6475d5f31dbe428ce7a0af079122af7a918',
    'successors/reflection-minimum-v1/results/audit.json': 'df8e59f020b3b3d206524c92021d1487d5fc70a9558feeaff21cab8464726b37'}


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
        assert len(pin) == 64 and sha(child(OWNER, name)) == pin, name
    wall_record = module('_finite_wall_parent_record', OWNER/'successors/interface-profile-v1/record.py')
    wall_record.checked(PINS['successors/interface-profile-v1/freeze.json'])
    surface = wall_record.source_metadata()
    wall = load(OWNER/'successors/interface-profile-v1/results/study.json')
    wall_audit = load(OWNER/'successors/interface-profile-v1/results/audit.json')
    reflection_record = module('_finite_wall_reflection_record', OWNER/'successors/reflection-minimum-v1/record.py')
    reflection_record.checked(PINS['successors/reflection-minimum-v1/freeze.json'])
    branch, states = reflection_record.parents()
    reflection = load(OWNER/'successors/reflection-minimum-v1/results/study.json')
    reflection_audit = load(OWNER/'successors/reflection-minimum-v1/results/audit.json')
    assert wall['status'] == wall_audit['status'] == reflection['status'] == 'PASS'
    assert wall_audit['study_sha256'] == PINS['successors/interface-profile-v1/results/study.json']
    assert reflection_audit['status'] == 'PASS' and reflection_audit['study_sha256'] == PINS['successors/reflection-minimum-v1/results/study.json']
    assert len(surface['profiles']) == 4 and len(branch['cards']) == 42
    assert len(states['views']) == 147 and len(states['source_states']) == 1470
    bases = {x['w']: x for x in surface['cohort']['profiles']}
    profiles = [{**x, 'minimum': bases[x['w']]['minimum']} for x in surface['profiles']]
    nodes = {x['w']: [tuple(map(Q, v)) for v in wall_record.body(x)['nodes']] for x in profiles}
    return profiles, nodes, wall, branch, reflection, states


def arithmetic():
    return module('_finite_wall_independent_integer', OWNER/'successors/surface-energy-v1/audit.py')


def checked(pin):
    assert sha(HERE/'freeze.json') == pin
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, expected in mapping.items():
            assert sha(child(base, name)) == expected, name
    p = load(HERE/'protocol.json')
    assert p['version'] == VERSION and p['quantiles'] == ['1/16', '1/8', '1/4']
    assert p['depth_fractions'] == ['0', '1/100', '1/10', '1/2', '9/10']
    assert p['quadrature_cells_per_half'] == 1024 and p['maximum_endpoint_bracket_width'] == '1/1000000000000'
    assert p['bulk_root_refinement_bits'] == 96 and p['bulk_minimum_output_bits'] == 128
    assert p['new_measurements'] == 0 and p['physical_validation'] is False and p['operating_authority'] == 'none'
    return p
