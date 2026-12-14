"""Bounded records and immutable sources for the half-mean theorem."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/half-mean-global/1.0.0'
spec = importlib.util.spec_from_file_location('_half_mean_prior_records', HERE.parent/'projection-defect-v1/record.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
sha, encoded, digest, load, write, child = prior.sha, prior.encoded, prior.digest, prior.load, prior.write, prior.child
PINS = {**prior.PINS, 'projection-defect-v1': {
    'freeze.json': 'd069b33a3faa571960e61709d6fa55beb2805e530007c50b5e1a40504d1e30d2',
    'protocol.json': 'f31537386fd44369d323827ba6c443a8de7ebca6d24a51df727302e759c17dc1',
    'results/study.json': 'd66b6ab36fa4cf9a01b508422630ac1678bf2bbf0885d0f6215cc88d1e86351a',
    'results/audit.json': 'a40a8a42dd89a1137e0d4ed133cbe2bf5b444355b508003c1f424536ca6a4007',
}}
PAIR = 'TWO_REFLECTED_FUNDAMENTAL_GLOBAL_MINIMIZERS'
UNIFORM = 'UNIFORM_UNIQUE_GLOBAL_MINIMIZER'
OPEN_GRID = 'BELOW_REFLECTION_GATE_GENERAL_GLOBAL_SHAPE_UNRESOLVED'
OPEN_PERIOD = 'POSITIVE_PROJECTION_DEFICIT_GLOBAL_GAP_BOUNDED'


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def checked(pin):
    need(sha(HERE/'freeze.json') == pin, 'external freeze identity')
    freeze = load(HERE/'freeze.json')
    need(freeze['version'] == VERSION and freeze['before_first_complete_matrix'] is True, 'freeze and version')
    for scope, files in [(HERE, freeze['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, expected in files.items():
            need(sha(child(scope, name)) == expected, f'source identity {name}')
    protocol = load(HERE/'protocol.json')
    need(protocol['version'] == VERSION, 'protocol version')
    return protocol


def parents():
    scale, reflection = prior.parents()
    base = HERE.parent/'projection-defect-v1'
    pins = PINS['projection-defect-v1']
    for name, expected in pins.items():
        need(sha(child(base, name)) == expected, f'projection source {name}')
    projection = load(base/'results/study.json')
    verification = load(base/'results/audit.json')
    need(projection['status'] == verification['status'] == 'PASS', 'accepted projection source')
    need(verification['study_sha256'] == pins['results/study.json'] and verification['counts'] == projection['counts'], 'projection audit linkage')
    return scale, reflection, projection


def header(pin, protocol):
    return {'version': VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': PINS,
        'theorem': protocol['theorem'], 'units': protocol['units'], 'limits': protocol['limits'],
        'closed_half_mean_all_positive_stiffness_classified': True, 'projection_deficit_reclassified': False,
        'old_period_quadratures_reexecuted': False, 'old_frozen_records_rewritten': False,
        'unequal_mean_classified': False, 'kinetic_stability_proven': False,
        'physical_validation': False, 'new_measurements': 0, 'operating_authority': 'none',
        'native_or_pack_admission': False}
