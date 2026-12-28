"""Focused real-data certificate refusals and FND-01 exchange integrity."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
from analyze_sensor_affinity import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record
import source


def emit(name, value, check):
    path = OUT/('sensor-affinity-'+name+'.json')
    if check:
        assert path.read_bytes() == record.encoded(value)
    else:
        record.write(path, value)


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    report = record.load(STAGE/'results/study.json')
    # The unchanged full report is independently reconstructed once. The actual
    # first-trace certificates below are focused controls, not whole-cohort replays.
    assert record.pack(domain.verify(report, FREEZE, STUDY)) == record.load(STAGE/'results/audit.json')
    minutes, points = next(source.traces(independent=True))
    original = {k: v for k, v in report['rows'][0].items() if k not in ['rest_label_minutes', 'source_rows']}
    assert minutes == report['rows'][0]['rest_label_minutes']
    changes = [
        ('gain-altered', lambda r: r.update(slope_V_per_V='0')),
        ('offset-altered', lambda r: r.update(offset_V='0')),
        ('residual-zeroed', lambda r: r.update(minimum_uniform_residual_V='0')),
        ('upper-extreme-forged', lambda r: r.update(positive_extreme_source_row=-1)),
        ('lower-extreme-forged', lambda r: r.update(negative_extreme_source_row=-1)),
        ('dual-weight-altered', lambda r: r['dual'][0].update(weight='1')),
        ('dual-predictor-forged', lambda r: r['dual'][0].update(sensor_top_V='1')),
        ('dual-target-forged', lambda r: r['dual'][0].update(sensor_bottom_V='1')),
        ('dual-row-forged', lambda r: r['dual'][0].update(source_row=-1)),
        ('dual-point-omitted', lambda r: r['dual'].pop()),
    ]
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert fake != original
        try:
            domain.certificate(points, fake)
        except ValueError as error:
            checks.append({'case': name, 'scope': 'focused_actual_first_trace_certificate', 'rejected': True,
                'structured_errors': [{'code': 'sensor_affinity_certificate_rejection', 'message': str(error)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value = {'status': 'PASS', 'positive_full_audit_recomputed': True, 'focused_actual_certificate_refusals': len(checks),
        'focused_source_rows': len(points), 'checks': checks, 'checker_sha256': record.sha(Path(__file__)),
        'study_sha256': STUDY, 'audit_sha256': AUDIT, 'exceptions_counted': ['ValueError'], 'physical_validation': False}
    emit('negative', value, check)
    print({'status': 'PASS', 'focused_certificate_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    source.accepted()
    path = OUT/'sensor-affinity-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
             ('analysis', OUT/'sensor-affinity-analysis.json'), ('fits', OUT/'sensor-affinity-fits.csv'), ('duals', OUT/'sensor-affinity-duals.csv')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != p['unit_roles']:
            found.append({'code': 'sensor_affinity_units', 'path': 'units'})
        if obj['producer_version'] != 'sha256:'+FREEZE:
            found.append({'code': 'sensor_affinity_producer', 'path': 'producer_version'})
        return found
    artifacts, checks = [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:sensor-affinity:1.0.0:'+name, 'project_id': 'EN-02',
            'artifact_type': 'LiteralThermalChannelAffineEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'en02/sensor-affinity/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['unit_roles'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+source.PINS['results/study.json'], 'urn:sha256:'+record.sha(STAGE/'source-binding.json')],
                'parent_artifact_ids': []}, 'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        target = OUT/('sensor-affinity-'+name+'.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['residual'] = 'W'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'FND_source_changed': False, 'new_dataset_issued': False, 'new_measurements': 0,
        'source_bindings_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']), 'physical_validation': False}
    emit('fnd', value, check)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['negative', 'contracts'])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    globals()[args.mode](args.check)
