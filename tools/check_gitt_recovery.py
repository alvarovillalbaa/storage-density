"""Reject reported-pair promotions and carry complete source manifests via FND."""
import argparse
import copy
from datetime import datetime, timezone
import gzip
import hashlib
import importlib.util
from pathlib import Path
import sys
import analyze_gitt_recovery as display

OWNER, STAGE, OUT = display.OWNER, display.STAGE, display.OUT
sys.path.insert(0, str(STAGE))
import record
spec = importlib.util.spec_from_file_location('_gitt_recovery_auditor', STAGE/'audit.py')
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


def negative():
    original = record.load(STAGE/'results/study.json')
    audit.verify(original)
    cases = [
        ('incomplete-cohort-as-complete', lambda d: d.update(source_admission='PARTIAL_COHORT')),
        ('omit-trace', lambda d: d['traces'].pop()),
        ('omit-offset-slot', lambda d: d['windows'].pop()),
        ('wrong-selected-source-index', lambda d: d['windows'][0].update(after_index=0)),
        ('alter-recorded-ratio', lambda d: d['windows'][0].update(apparent_recovery_ratio_ohm=1.0)),
        ('erase-source-band', lambda d: d['traces'][0]['sample_classes'].update(BAND=0)),
        ('invent-clock-reversal', lambda d: d['traces'][0].update(clock_reversals=1)),
        ('wrong-current-unit', lambda d: d['unit_roles'].update(current='mA')),
        ('promote-R0-identification', lambda d: d.update(physical_parameters_identified=True)),
        ('promote-physical-validation', lambda d: d.update(physical_validation=True)),
        ('promote-native-admission', lambda d: d.update(native_admission=True)),
        ('claim-whole-archive-SHA', lambda d: d.update(whole_archive_publisher_SHA256_verified=True)),
        ('claim-unpickle-execution', lambda d: d.update(arbitrary_unpickling=True)),
        ('claim-fitted-model', lambda d: d.update(fit_performed=True))]
    checks = []
    for label, mutate in cases:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert fake != original
        try:
            audit.verify(fake)
        except (AssertionError, ValueError, KeyError) as exc:
            checks.append({'case': label, 'rejected': True, 'error_class': type(exc).__name__})
        else:
            raise AssertionError('corruption accepted:'+label)
    text = gzip.decompress((STAGE/'results/source-rows.csv.gz').read_bytes())
    changed = text.replace(b',0x0.0p+0,', b',-0x0.0p+0,', 1)
    assert changed != text
    trimmed = text[:text.rfind(b'\n', 0, len(text)-1)+1]
    bit_checks = []
    for name, body in [('negative-zero-sign', changed), ('missing-final-source-row', trimmed)]:
        fake = copy.deepcopy(original)
        fake['source_hex_CSV_sha256'] = hashlib.sha256(body).hexdigest()
        try:
            display.trace_bits(fake, body)
        except (AssertionError, ValueError, KeyError):
            bit_checks.append({'case': name, 'rejected': True, 'global_body_digest_updated_for_test': True})
        else:
            raise AssertionError('bitwise corruption accepted')
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'bitwise_source_refusals': len(bit_checks),
        'checks': checks, 'bit_checks': bit_checks, 'source_or_frozen_outcomes_changed': False}
    with (OUT/'gitt-recovery-negative.json').open('xb') as f:
        f.write(record.enc(result))
    print({'status': 'PASS', 'report_refusals': len(checks), 'bit_refusals': len(bit_checks)})


def contracts():
    sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    freeze = display.PINS['freeze.json']
    assert record.sha(STAGE/'freeze.json') == freeze
    d, p = record.load(STAGE/'results/study.json'), record.load(STAGE/'protocol.json')
    units = p['units']
    manifest = {'version': 'en02/gitt-recovery/source-manifest/1.0.0', 'DOI': '10.17632/98thdkgp8z.1',
        'source_url': 'https://data.mendeley.com/datasets/98thdkgp8z/1', 'source_license_declared': 'CC BY 4.0',
        'record_granularity': 'five complete electrical source traces,not independent physical cells',
        'complete_members': 5, 'source_point_rows': 176320, 'source_numeric_cells': 528960,
        'object_ETag': record.load(STAGE/'acquisition-plan.json')['object_ETag'],
        'members': [{**t, 'compressed_path': 'successors/gitt-recovery-v1/source/nmc-iv-'+str(t['rest_label_minutes'])+'-deflate.deflate'} for t in d['traces']],
        'source_hex_CSV': {'path': 'successors/gitt-recovery-v1/results/source-rows.csv.gz', 'sha256': d['source_hex_CSV_gzip_sha256']},
        'whole_archive_SHA256_verified': False, 'physical_parameters_identified': False, 'native_admission': False}
    manifest_path = OUT/'gitt-recovery-source-manifest.json'
    with manifest_path.open('xb') as f:
        f.write(record.enc(manifest))
    created = datetime.now(timezone.utc).isoformat()
    artifacts, checks = [], []
    for label, path, cls in [('source-manifest', manifest_path, 'literature'), ('source-rows', STAGE/'results/source-rows.csv.gz', 'literature'),
        ('freeze', STAGE/'freeze.json', 'derived'), ('study', STAGE/'results/study.json', 'derived'),
        ('audit', STAGE/'results/audit.json', 'derived'), ('analysis', OUT/'gitt-recovery-analysis.json', 'derived')]:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:gitt-recovery:1.0.0:'+label, 'project_id': 'EN-02',
            'artifact_type': 'RecordedCurrentInterruptionEvidence', 'producer_version': 'sha256:'+freeze,
            'payload_schema': 'en02/gitt-recovery/'+label+'/1.0.0', 'payload_path': str(path.relative_to(OWNER)),
            'payload_sha256': record.sha(path), 'units': units, 'evidence_class': cls,
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+freeze,
                'source_refs': ['successors/gitt-recovery-v1/reference.md', 'https://doi.org/10.17632/98thdkgp8z.1'], 'parent_artifact_ids': []},
            'limitations': p['limits']}
        def errors(v):
            result = validate(v, 'artifact', root=OWNER)+verify_payloads(v, root=OWNER)
            if v['units'] != units:
                result.append({'code': 'gitt_recorded_pair_units_mismatch', 'path': 'units'})
            return result
        assert not errors(obj), errors(obj)
        target = OUT/('gitt-recovery-'+label+'.artifact.json')
        with target.open('xb') as f:
            f.write(record.enc(obj))
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units'] = dict(units, ratio='identified physical R0')
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    dataset = {'schema_version': '0.1.0', 'dataset_id': 'EN-02:NMC811:GITT:five-traces:1.0.0', 'project_id': 'EN-02',
        'source_url': manifest['source_url'], 'source_version': 'DOI10.17632/98thdkgp8z.1:exact-member-manifest:sha256:'+record.sha(manifest_path),
        'accessed_on': '2026-11-21', 'evidence_class': 'literature', 'rights': {'status': 'unresolved',
            'basis': 'Publisher declares CC BY4.0;source attribution retained,independent rights/source review pending',
            'allowed_uses': [], 'redistribution': 'requires_review'}, 'sensitivity': 'public_nonpersonal',
        'row_count': 5, 'parent_dataset_ids': [],
        'payload': {'artifact_id': 'EN-02:gitt-recovery:1.0.0:source-manifest', 'locator': str(manifest_path.relative_to(OWNER)),
            'sha256': record.sha(manifest_path), 'hash_scope': 'payload'},
        'split_policy': {'grouping_key': 'five source trace records,not five specimens;176320nested source points',
            'time_policy': 'Source-relative seconds and original order;no switch-time interpolation or clock authentication',
            'holdout_access_policy': 'Complete cohort exposed;no untouched independent holdout',
            'deduplication_policy': 'No point or trace removal;equal timestamps retained and reversals explicitly refuse'},
        'splits': [{'name': 'trace-'+str(t['rest_label_minutes'])+'min', 'record_ids': [t['member']]} for t in d['traces']],
        'limitations': p['limits']}
    errors = validate(dataset, 'dataset', root=OWNER)+verify_payloads(dataset, root=OWNER)
    assert not errors, errors
    path = OUT/'gitt-recovery-dataset.json'
    with path.open('xb') as f:
        f.write(record.enc(dataset))
    result = {'status': 'PASS', 'artifacts': artifacts, 'tamper_refusals': len(checks), 'checks': checks,
        'dataset_path': path.name, 'dataset_sha256': record.sha(path), 'trace_records': 5, 'nested_source_points': 176320,
        'source_manifest_path': manifest_path.name, 'source_manifest_sha256': record.sha(manifest_path),
        'rights_grant_claimed': False, 'FND_source_changed': False, 'physical_validation': False}
    with (OUT/'gitt-recovery-fnd.json').open('xb') as f:
        f.write(record.enc(result))
    print({'status': 'PASS', 'artifacts': len(artifacts), 'trace_records': 5, 'tamper_refusals': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['negative', 'contracts'])
    globals()[parser.parse_args().mode]()
