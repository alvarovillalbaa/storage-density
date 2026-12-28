"""Read the pinned unequal-mean study and write canonical successor records."""
from collections import Counter
from fractions import Fraction as Q
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/off-half-global/1.0.0'
PARENT = HERE.parent/'off-half-coexistence-v1'
PINS = {'freeze.json': '8790b28486d4fceb5fb4381855d22a36406ecea570388842b75d796e9a576c42',
        'results/study.json': 'b6dc952e9598b809b2063987b8272a52047a135c87ac09832f85fab96b8ab58e',
        'results/audit.json': '30145702520cef903bc44da4238e1508b3e28a6f4ab0ff217c0a87461f90753c'}
spec = importlib.util.spec_from_file_location('_off_half_global_parent', PARENT/'record.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha, encoded, digest, load, write, child, need = old.sha, old.encoded, old.digest, old.load, old.write, old.child, old.need
OPEN = old.UNRESOLVED
CLOSED = 'EXACT_LINEAR_THRESHOLD_UNIFORM_UNIQUE_AT_CRITICAL'


def checked(pin):
    path = HERE/'freeze.json'
    need(sha(path) == pin, 'external freeze identity')
    freeze = load(path)
    need(freeze['before_first_complete_matrix'] and freeze['version'] == VERSION, 'frozen version')
    for base, files in [(HERE, freeze['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, expected in files.items():
            need(sha(child(base, name)) == expected, f'frozen source {name}')
    protocol = load(HERE/'protocol.json')
    need(protocol['version'] == VERSION and protocol['views'] == 147 and protocol['grid_roles'] == 1470
         and protocol['target_views'] == 36 and protocol['bernstein_degree'] == 40, 'protocol cohort')
    return protocol


def sources(protocol):
    for name, expected in PINS.items():
        need(sha(child(PARENT, name)) == expected, f'parent identity {name}')
    study, audit = [load(PARENT/f'results/{role}.json') for role in ('study', 'audit')]
    need(study['status'] == audit['status'] == 'PASS' and study['freeze_sha256'] == PINS['freeze.json']
         and audit['study_sha256'] == PINS['results/study.json'] and study['counts'] == audit['counts'], 'parent linkage')
    rows, states = study['views'], study['inherited_states']
    views = {v['view_id']: v for v in rows}
    need(len(views) == len(rows) == protocol['views'], 'all inherited views')
    need(len({s['case_id'] for s in states}) == len(states) == protocol['grid_roles'], 'all inherited states')
    need(Counter(r['coexistence_status'] for r in rows) ==
         {old.ZERO: 87, 'MEAN_HALF_UNIFORM_UNIQUE_AT_CRITICAL': 4, old.COEXISTS: 20, OPEN: 36}, 'all source roles')
    for s in states:
        v = views[s['view_id']]
        need((s['w'], s['mean']) == (v['w'], v['mean']) and Q(s['b']) > 0, 'source grid identity')
    return rows, states


def candidates():
    data = load(HERE/'candidates.json')
    need(data['entropy_terms'] == 6 and data['segments'] == 12 and data['scale'] == 10000, 'finite witness contract')
    found = {(Q(c['w']), Q(c['m'])): c['scaled_higher_coefficients'] for c in data['cases']}
    need(set(found) == {(Q(3), Q(1,4)), (Q(4), Q(1,5)), (Q(6), Q(3,20))}, 'proposal views')
    for fields in found.values():
        need(len(fields) == data['segments'] and all(len(row) == 2 and all(type(i) is int for i in row)
                                                    for row in fields), 'proposal segments')
    return data['entropy_terms'], {key: [tuple(Q(x, data['scale']) for x in row) for row in coeffs]
                                  for key, coeffs in found.items()}


def header(pin, protocol):
    return {'status': 'PASS', 'version': VERSION, 'freeze_sha256': pin, 'parent_pins': PINS,
            'units': protocol['units'], 'limits': protocol['limits'], 'new_measurements': 0,
            'physical_validation': False, 'operating_authority': 'none'}
