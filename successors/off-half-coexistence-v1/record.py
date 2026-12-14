"""Canonical records and immutable threshold and half-mean sources."""
from collections import Counter
from fractions import Fraction as Q
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/off-half-coexistence/1.0.0'
COUPLED = 'coupled-entropy-v1'
HALF = 'half-mean-global-v1'
PINS = {
    COUPLED: {
        'freeze.json': '9d03a9a77aa7ff1f4b8baac98c82a39bc7ba4b8318513b36ba83b42e50b6e7d5',
        'results/study.json': 'd1244a58a39073f5d2f9bfa67b960ae155f4180e12539e2face2aa24b7060286',
        'results/audit.json': 'e91dc2c2e913f4ed23c8cb6630f292433c7530c117c5a37a8d72830b3bee6cf4',
    },
    HALF: {
        'freeze.json': 'e969406b5f4cc4484d84889cb8b473bea7ab2d25624479173bce836e141a50b4',
        'results/study.json': 'abf24fa2c16b923615374f444b4649b4b8a746e1b23d05cc43132515db66aeb2',
        'results/audit.json': '411efbf600a7ceb0abff6adbfabd3da9884ef992f68f5fabeb081c6da2afb504',
    },
}
spec = importlib.util.spec_from_file_location('_off_half_records', HERE.parent / HALF / 'record.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha, encoded, digest, load, write, child, need = old.sha, old.encoded, old.digest, old.load, old.write, old.child, old.need
OPEN = 'ENCLOSED_NOT_EXACT'
ZERO = 'EXACT_ZERO'
HALF_POSITIVE = 'EXACT_POSITIVE'
COEXISTS = 'UNIFORM_AND_REFLECTED_MONOTONE_MINIMA_AT_CRITICAL'
UNRESOLVED = 'POSITIVE_CRITICAL_ATTAINMENT_UNRESOLVED'


def checked(pin):
    need(sha(HERE / 'freeze.json') == pin, 'external freeze identity')
    freeze = load(HERE / 'freeze.json')
    need(freeze['version'] == VERSION and freeze['before_first_complete_matrix'], 'frozen version')
    for base, files in [(HERE, freeze['files_sha256']), (OWNER, load(HERE / 'source-binding.json')['owner_files'])]:
        for name, expected in files.items():
            need(sha(child(base, name)) == expected, f'source identity {name}')
    p = load(HERE / 'protocol.json')
    need(p['version'] == VERSION and p['parameter_views'] == 147 and p['inherited_states'] == 1470, 'protocol cohort')
    need(p['open_off_half_views'] == 56 and p['root_bisections'] == 48, 'protocol calculation')
    return p


def sources(p):
    reports = {}
    for label, pins in PINS.items():
        base = HERE.parent / label
        for name, h in pins.items():
            need(sha(child(base, name)) == h, f'accepted parent {label}/{name}')
        study, audit = [load(base / f'results/{phase}.json') for phase in ('study', 'audit')]
        need(study['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == pins['results/study.json'],
             'parent audit linkage')
        need(study['freeze_sha256'] == pins['freeze.json'], 'parent freeze linkage')
        reports[label] = study
    threshold, half = reports[COUPLED], reports[HALF]
    need(half['closed_half_mean_all_positive_stiffness_classified'] is True, 'half-mean theorem')
    views, states = threshold['views'], threshold['source_states']
    need(len(states) == p['inherited_states'] == len({row['case_id'] for row in states}), 'state completeness')
    need(len(views) == p['parameter_views'] == len({row['view_id'] for row in views}), 'view completeness')
    counts = Counter(row['all_field_critical_status'] for row in views)
    need(counts == {ZERO: 87, HALF_POSITIVE: 4, OPEN: p['open_off_half_views']}, 'source view dispositions')
    for entry in views:
        if entry['all_field_critical_status'] == HALF_POSITIVE:
            w, m = Q(entry['w']), Q(entry['mean'])
            need(m == Q(1, 2) and list(map(Q, entry['new_critical_b_interval'])) == [2*w-4]*2, 'half-mean threshold')
    return views, states


def header(pin, p):
    return {'status': 'PASS', 'version': VERSION, 'freeze_sha256': pin, 'parent_pins': PINS,
            'limits': p['limits'], 'units': p['units'], 'physical_validation': False,
            'new_measurements': 0, 'operating_authority': 'none'}
