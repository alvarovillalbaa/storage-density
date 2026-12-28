"""Admit the exposed parent result vocabulary and retain the frozen calculation."""
from collections import Counter
from fractions import Fraction as Q
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
SCIENCE = HERE.parent/'off-half-global-v1'
SCIENCE_PIN = '3d8e63a4fee1e46729fb2983627b07444340fdef76768ae2fdf80c3b0563f1b4'
VERSION = 'en02/off-half-global/1.0.1'
spec = importlib.util.spec_from_file_location('_off_half_global_science', SCIENCE/'record.py')
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
sha, encoded, digest, load, write, child, need = (prior.sha, prior.encoded, prior.digest,
                                                 prior.load, prior.write, prior.child, prior.need)
OPEN, CLOSED, PINS = prior.OPEN, prior.CLOSED, prior.PINS
candidates = prior.candidates
sys.path.append(str(SCIENCE))


def checked(pin):
    sealed = HERE/'freeze.json'
    need(sha(sealed) == pin, 'external freeze identity')
    data = load(sealed)
    need(data['before_first_complete_matrix'] and data['version'] == VERSION, 'frozen source correction')
    for base, files in [(HERE,data['files_sha256']),(OWNER,load(HERE/'source-binding.json')['owner_files'])]:
        for name, expected in files.items():
            need(sha(child(base,name)) == expected, f'frozen source {name}')
    return {**prior.checked(SCIENCE_PIN), 'version':VERSION}


def dispositions(rows):
    expected = {'NO_POSITIVE_CRITICAL_POINT':87, 'MEAN_HALF_UNIFORM_UNIQUE_AT_CRITICAL':4,
                prior.old.COEXISTS:20, OPEN:36}
    need(Counter(r['coexistence_status'] for r in rows) == expected, 'all parent result roles')


def sources(protocol):
    base = prior.PARENT
    for name, expected in PINS.items():
        need(sha(child(base,name)) == expected, f'parent identity {name}')
    study, audit = [load(base/f'results/{r}.json') for r in ('study','audit')]
    need(study['status'] == audit['status'] == 'PASS' and study['freeze_sha256'] == PINS['freeze.json']
         and audit['study_sha256'] == PINS['results/study.json'] and study['counts'] == audit['counts'], 'parent linkage')
    rows, states = study['views'], study['inherited_states']
    indexed = {v['view_id']:v for v in rows}
    need(len(indexed) == len(rows) == protocol['views'], 'all inherited views')
    need(len({s['case_id'] for s in states}) == len(states) == protocol['grid_roles'], 'all inherited states')
    dispositions(rows)
    for s in states:
        v = indexed[s['view_id']]
        need((s['w'],s['mean']) == (v['w'],v['mean']) and Q(s['b']) > 0, 'source grid identity')
    return rows, states


def header(pin, protocol):
    return {**prior.header(pin,protocol), 'version':VERSION, 'scientific_freeze_sha256':SCIENCE_PIN}
