"""Verify the half-mean application and its portable evidence envelopes."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
OUT = OWNER/'docs/results/2026/11-24'
STAGE = OWNER/'successors/half-mean-global-v1'
sys.path.insert(0, str(STAGE))
import audit
import record

FREEZE = 'e969406b5f4cc4484d84889cb8b473bea7ab2d25624479173bce836e141a50b4'
STUDY = 'abf24fa2c16b923615374f444b4649b4b8a746e1b23d05cc43132515db66aeb2'
AUDIT = '411efbf600a7ceb0abff6adbfabd3da9884ef992f68f5fabeb081c6da2afb504'


def admitted():
    p = record.checked(FREEZE)
    study, verification = STAGE/'results/study.json', STAGE/'results/audit.json'
    assert record.sha(study) == STUDY and record.sha(verification) == AUDIT
    result = record.load(study)
    assert record.encoded(audit.evaluate(result, FREEZE, STUDY, p)) == verification.read_bytes()
    return result, p


def verify_negative(result, protocol):
    checks = []
    mutations = {
        'remove_period': lambda r: r['period_roles'].pop(),
        'duplicate_grid': lambda r: r['grid_roles'].append(r['grid_roles'][0]),
        'erase_deficit': lambda r: r['period_roles'][0].update(retained_projection_deficit_interval=[0, 0]),
        'false_positive_gap': lambda r: r['period_roles'][0].update(fundamental_to_global_energy_gap=[0, '1/1000']),
        'false_uniform': lambda r: r['period_roles'][0].update(status=record.UNIFORM),
        'trial_upper_wrong': lambda r: r['period_roles'][0].update(minimum_relative_to_uniform_upper=0),
        'erase_absence': lambda r: r['legacy_no_orbit_cards'].pop(),
        'boolean_orientation': lambda r: next(x for x in r['grid_roles'] if x['orientations'] == 1).update(orientations=True),
        'claim_validation': lambda r: r.update(physical_validation=True),
        'claim_off_half': lambda r: r.update(unequal_mean_classified=True),
    }
    for name, mutate in mutations.items():
        modified = deepcopy(result)
        mutate(modified)
        try:
            audit.evaluate(modified, FREEZE, STUDY, protocol)
        except ValueError as exc:
            assert str(exc) == 'complete typed theorem application'
            checks.append({'case': name, 'rejected': True, 'reason': str(exc)})
        else:
            raise AssertionError(name)
    return checks


def contracts(result, protocol, created):
    from research_contracts import validate, verify_payloads

    parent_path = OWNER/'docs/results/2026/11-22/projection-defect-study.artifact.json'
    source = record.load(parent_path)
    assert source['payload_sha256'] == record.PINS['projection-defect-v1']['results/study.json']
    assert validate(source, 'artifact', root=OWNER)+verify_payloads(source, root=OWNER) == []
    sources = ['urn:sha256:'+v for pins in record.PINS.values() for v in pins.values()]
    sources.append('urn:sha256:'+record.sha(STAGE/'source-binding.json'))
    producer = 'sha256:'+FREEZE
    parent_ids = [source['artifact_id']]

    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for name, value in [('units', protocol['units']), ('producer_version', producer), ('evidence_class', 'derived')]:
            if obj[name] != value:
                found.append({'code': 'half_mean_'+name, 'path': name})
        provenance = obj['provenance']
        if provenance['source_refs'] != sources or provenance['parent_artifact_ids'] != parent_ids or provenance['producer_revision'] != producer:
            found.append({'code': 'half_mean_source_graph', 'path': 'provenance'})
        return found

    artifacts, checks = {}, []
    for name, location in [('freeze', 'freeze.json'), ('study', 'results/study.json'), ('audit', 'results/audit.json')]:
        payload = STAGE/location
        obj = {'schema_version': '0.1.0', 'artifact_id': f'EN-02:half-mean-global:1.0.0:{name}',
            'project_id': 'EN-02', 'artifact_type': 'RegularSolutionGlobalMinimumEvidence', 'producer_version': producer,
            'payload_schema': f'en02/half-mean-global/{name}/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': protocol['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': producer, 'source_refs': sources,
                'parent_artifact_ids': parent_ids}, 'limitations': protocol['limits']}
        assert not errors(obj), errors(obj)
        artifacts[f'half-mean-global-{name}.artifact.json'] = obj
        mutations = {'payload_hash': ('payload_sha256', '0'*64), 'producer': ('producer_version', 'main'),
            'units': ('units', {**protocol['units'], 'energy_relative_to_uniform': 'J'})}
        if name == 'study':
            mutations['false_empirical'] = ('evidence_class', 'empirical')
            mutations['wrong_parent'] = ('provenance', {**obj['provenance'], 'parent_artifact_ids': []})
            mutations['missing_source'] = ('provenance', {**obj['provenance'], 'source_refs': sources[:-1]})
        for label, (field, value) in mutations.items():
            found = errors({**obj, field: value})
            assert found, (name, label)
            checks.append({'artifact': name, 'case': label, 'rejected': True, 'structured_errors': found})
    return artifacts, {'status': 'PASS', 'created_at': created, 'source_ref_count': len(sources),
        'source_parent_artifact_sha256': record.sha(parent_path), 'period_joins_checked': result['counts']['period_jobs'],
        'checks': checks, 'physical_validation': False, 'new_measurements': 0}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    result, protocol = admitted()
    name = 'half-mean-global-portable.json'
    created = record.load(OUT/name)['created_at'] if args.check else datetime.now(timezone.utc).isoformat()
    payloads, receipt = contracts(result, protocol, created)
    receipt['negative_report_checks'] = verify_negative(result, protocol)
    receipt['artifact_sha256'] = {name: record.digest(body) for name, body in payloads.items()}
    payloads[name] = receipt
    if not args.check:
        assert all(not (OUT/n).exists() for n in payloads)
    for name, body in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == record.encoded(body), name
        else:
            record.write(OUT/name, body)
    print(json.dumps({'status': 'PASS', 'artifact_envelopes': len(receipt['artifact_sha256']),
        'envelope_refusals': len(receipt['checks']), 'report_refusals': len(receipt['negative_report_checks'])}))


if __name__ == '__main__':
    main()
