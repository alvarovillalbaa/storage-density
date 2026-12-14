"""Reopen the certificates, exact summary and FND-01 provenance (1.0.1)."""
import argparse
from collections import Counter
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
OUT = OWNER / 'docs/results/2026/11-24'
STAGE = OWNER / 'successors/off-half-coexistence-v1'
PREFIX = 'off-half-coexistence-'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from research_contracts import validate, verify_payloads

FREEZE = '8790b28486d4fceb5fb4381855d22a36406ecea570388842b75d796e9a576c42'
STUDY = 'b6dc952e9598b809b2063987b8272a52047a135c87ac09832f85fab96b8ab58e'
AUDIT = '30145702520cef903bc44da4238e1508b3e28a6f4ab0ff217c0a87461f90753c'


def analysis(value):
    open_views = [r for r in value['views'] if r['ramp']]
    confirmed = [r for r in open_views if r['coexistence_status'] == record.COEXISTS]
    by_id = {(r['w'], Q(r['mean'])): r for r in open_views}
    pairs = []
    for r in open_views:
        m = Q(r['mean'])
        if m >= Q(1, 2):
            continue
        reflected = by_id[r['w'], 1-m]
        a, b = [list(map(Q, row['critical_interval'])) for row in (r, reflected)]
        common = [max(a[0], b[0]), min(a[1], b[1])]
        assert common[0] <= common[1]
        assert r['coexistence_status'] == reflected['coexistence_status']
        pairs.append({'w': r['w'], 'views': [r['view_id'], reflected['view_id']],
                      'reflected_mean_pair': [m, 1-m], 'common_critical_interval': common,
                      'distinct_source_intervals': a != b})
    tightened = [r['view_id'] for r in open_views if r['critical_interval'] != r['parent_critical_interval']]
    grid = set(value['grid_state_ids_refuted_by_new_ramps'])
    statuses = Counter(r['parent_status'] for r in value['inherited_states'] if r['case_id'] in grid)
    ranges = {}
    for field in ('excursion_toward_half_strict_lower', 'composition_variance_strict_lower'):
        values = [Q(r['separation'][field]) for r in confirmed]
        ranges[field] = [min(values), max(values)]
    return {'status': 'PASS', 'study_sha256': STUDY, 'coexistence_by_interaction': dict(Counter(r['w'] for r in confirmed)),
            'bound_ranges': ranges, 'reflected_pairs_checked': len(pairs), 'pair_intersections': pairs,
            'tightened_view_ids': tightened, 'prior_grid_labels_among_ramp_refutations': dict(statuses)}


def refused(value, protocol):
    def first_coexistence(report):
        return next(r for r in report['views'] if r['separation'])

    cases = [
        ('omit_view', lambda x: x['views'].pop()),
        ('omit_state', lambda x: x['inherited_states'].pop()),
        ('coexistence_without_certificate', lambda x: first_coexistence(x).update(separation=None)),
        ('invent_threshold', lambda x: first_coexistence(x)['critical_interval'].__setitem__(1, '100')),
        ('invent_profile_amplitude', lambda x: first_coexistence(x)['separation'].update(excursion_toward_half_strict_lower='1')),
        ('changed_parent_pin', lambda x: x['parent_pins'][record.COUPLED].update({'results/study.json': '0'*64})),
        ('physical_promotion', lambda x: x.update(physical_validation=True)),
        ('invent_source_grid_refutation', lambda x: x['grid_state_ids_refuted_by_new_ramps'].append('w0:b0:x0')),
    ]
    out = []
    for name, mutate in cases:
        altered = deepcopy(value)
        mutate(altered)
        try:
            audit.evaluate(altered, FREEZE, STUDY, protocol)
        except (AssertionError, TypeError) as exc:
            out.append({'case': name, 'rejected': True, 'error_type': type(exc).__name__})
        else:
            raise AssertionError(name)
    return out


def artifacts(protocol, created):
    paths = [OUT.parent/'11-21/coupled-entropy-study.artifact.json', OUT/'half-mean-global-study.artifact.json']
    parents = []
    for label, path in zip((record.COUPLED, record.HALF), paths, strict=True):
        obj = record.load(path)
        assert obj['payload_sha256'] == record.PINS[label]['results/study.json']
        assert not validate(obj, 'artifact', root=OWNER) and not verify_payloads(obj, root=OWNER)
        parents.append(obj['artifact_id'])
    sources = ['urn:sha256:'+pin for group in record.PINS.values() for pin in group.values()]
    revision = 'sha256:'+FREEZE

    def errors(obj):
        result = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for key, expected in [('units', protocol['units']), ('producer_version', revision), ('evidence_class', 'derived')]:
            if obj[key] != expected:
                result.append({'code': 'coexistence_'+key, 'path': key})
        chain = obj['provenance']
        if (chain['source_refs'], chain['parent_artifact_ids'], chain['producer_revision']) != (sources, parents, revision):
            result.append({'code': 'coexistence_source_chain', 'path': 'provenance'})
        return result

    checks, payloads = [], {}
    for role, name in [('freeze', 'freeze.json'), ('study', 'results/study.json'), ('audit', 'results/audit.json')]:
        location = STAGE/name
        obj = {'schema_version': '0.1.0', 'artifact_id': f'EN-02:off-half-coexistence:1.0.0:{role}',
               'project_id': 'EN-02', 'artifact_type': 'RegularSolutionCriticalCoexistence',
               'producer_version': revision, 'payload_schema': f'en02/off-half-coexistence/{role}/1.0.0',
               'payload_path': str(location.relative_to(OWNER)), 'payload_sha256': record.sha(location),
               'units': protocol['units'], 'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': revision,
                              'source_refs': sources, 'parent_artifact_ids': parents}, 'limitations': protocol['limits']}
        assert not errors(obj), errors(obj)
        payloads[PREFIX+role+'.artifact.json'] = obj
        for case, changes in [('payload', {'payload_sha256': '0'*64}), ('producer', {'producer_version': 'main'}),
                              ('units', {'units': {**protocol['units'], 'energy': 'J'}}),
                              ('provenance', {'provenance': {**obj['provenance'], 'parent_artifact_ids': []}})]:
            found = errors({**obj, **changes})
            assert found, case
            checks.append({'artifact': role, 'rejected': True, 'case': case, 'structured_errors': found})
    return payloads, checks


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    p = record.checked(FREEZE)
    study_path, audit_path = STAGE/'results/study.json', STAGE/'results/audit.json'
    assert record.sha(study_path) == STUDY and record.sha(audit_path) == AUDIT
    value = record.load(study_path)
    assert record.encoded(audit.evaluate(value, FREEZE, STUDY, p)) == audit_path.read_bytes()
    receipt = PREFIX+'portable.json'
    date = record.load(OUT/receipt)['created_at'] if a.check else datetime.now(timezone.utc).isoformat()
    entries, rejections = artifacts(p, date)
    summary = analysis(value)
    entries[receipt] = {'status': 'PASS', 'checker_version': '1.0.1', 'created_at': date, 'checks': rejections,
                        'report_checks': refused(value, p),
                        'artifact_sha256': {n: record.digest(v) for n, v in entries.items()},
                        'analysis_sha256': record.digest(summary), 'physical_validation': False}
    entries[PREFIX+'analysis.json'] = summary
    if not a.check:
        assert all(not (OUT/n).exists() for n in entries)
    for name, data in entries.items():
        if a.check:
            assert (OUT/name).read_bytes() == record.encoded(data), name
        else:
            record.write(OUT/name, data)
    print('PASS: exact summary, three FND-01 envelopes, 12 artifact and eight report refusals')


if __name__ == '__main__':
    main()
