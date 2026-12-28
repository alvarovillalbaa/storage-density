"""Join source views and preserve every accepted threshold and grid role."""
from fractions import Fraction as Q
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/coexistence-brackets/1.0.0'
TARGET = 'UNIFORM_AND_REFLECTED_MONOTONE_MINIMA_AT_CRITICAL'
GLOBAL = 'off-half-global-v1.0.1'
COEXISTENCE = 'off-half-coexistence-v1'
PINS = {
    GLOBAL: {'freeze.json':'4003c4b3ada701c74c6ac76dd56fa860db1797bdfefc7873a37e898e5292d4dd',
             'results/study.json':'6cd725003ad5e3030fd0dede8d156737dc3b1399db7be97d5e48aa934aa42b8e',
             'results/audit.json':'e1b780b13fa5ad37ce7e5fa146240e67919b14160e6133c9ad92588e3de420da'},
    COEXISTENCE: {'freeze.json':'8790b28486d4fceb5fb4381855d22a36406ecea570388842b75d796e9a576c42',
                  'results/study.json':'b6dc952e9598b809b2063987b8272a52047a135c87ac09832f85fab96b8ab58e',
                  'results/audit.json':'30145702520cef903bc44da4238e1508b3e28a6f4ab0ff217c0a87461f90753c'},
}


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


prior = module('_coexistence_brackets_io', HERE.parent/'off-half-global-v1'/'record.py')
sha, encoded, digest, load, write = prior.sha, prior.encoded, prior.digest, prior.load, prior.write
need, child = prior.need, prior.child


def checked(pin):
    path = HERE/'freeze.json'
    need(sha(path) == pin, 'external freeze identity')
    freeze = load(path)
    need(freeze['version'] == VERSION and freeze['before_first_complete_matrix'] is True, 'frozen local protocol')
    for base, files in [(HERE, freeze['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name,h in files.items():
            need(sha(child(base,name)) == h, 'frozen source '+name)
    p = load(HERE/'protocol.json')
    need(p['version'] == VERSION and p['physical_validation'] is False, 'protocol version')
    return p


def source(p):
    reports = {}
    for stage, pins in PINS.items():
        for name,h in pins.items():
            need(sha(child(HERE.parent/stage,name)) == h, 'inherited source '+name)
        result, audit = [load(HERE.parent/stage/f'results/{kind}.json') for kind in ('study', 'audit')]
        need(result['status'] == audit['status'] == 'PASS' and result['counts'] == audit['counts'] and
             result['freeze_sha256'] == audit['freeze_sha256'] == pins['freeze.json'] and
             audit['study_sha256'] == pins['results/study.json'], 'accepted inherited study and audit')
        reports[stage] = result
    old, recent = reports[COEXISTENCE], reports[GLOBAL]
    need(recent['inherited_views_sha256'] == digest(old['views']) and
         recent['inherited_grid_sha256'] == digest(old['inherited_states']), 'same complete view and grid domains')
    need(len(old['views']) == len(recent['views']) == p['source_views'] and
         len(old['inherited_states']) == p['source_grid_roles'], 'complete source sizes')
    views = []
    for a,b in zip(old['views'],recent['views'],strict=True):
        need(a['view_id'] == b['view_id'], 'same ordered view identity')
        views.append({'view_id':a['view_id'], 'w':a['w'], 'mean':a['mean'], 'status':b['status'],
                      'inherited_interval':b['critical_interval'], 'source_view_sha256':digest(b)})
    by_view = {x['view_id']:x for x in views}
    grid = old['inherited_states']
    need(len(by_view) == len(views) and len({r['case_id'] for r in grid}) == len(grid), 'unique source identities')
    for row in grid:
        view = by_view[row['view_id']]
        need((row['w'],row['mean']) == (view['w'],view['mean']), 'same grid composition')
    targets = {(Q(v['w']), Q(v['mean'])):v for v in views if v['status'] == TARGET}
    pairs = []
    for (w,m),v in targets.items():
        if m < Q(1,2):
            pairs.append((v, targets[w,1-m]))
    need(len(targets) == p['coexistence_roles'] == 2*len(pairs) and len(pairs) == p['complementary_pairs'],
         'all complementary coexistence views')
    exact_guards = {v['case_id']:v for v in recent['grid']}
    return views, grid, exact_guards, pairs
