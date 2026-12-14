"""Actual whole-report audit refusals and derived FND01 byte bindings."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
import analyze_quartet_moment as presentation

record = presentation.record
OWNER, STAGE, OUT = presentation.OWNER, presentation.STAGE, presentation.OUT
FREEZE, STUDY, AUDIT = presentation.FREEZE, presentation.STUDY, presentation.AUDIT


def negative(check=False):
    path = OUT / 'quartet-moment-negative.json'
    if check:
        result = record.load(path)
        assert result['status'] == 'PASS' and result['checker_sha256'] == record.sha(Path(__file__))
        assert result['study_sha256'] == STUDY and result['audit_sha256'] == AUDIT
        assert len(result['checks']) == result['complete_report_corruptions_refused'] == 8
        assert len({c['case'] for c in result['checks']}) == 8 and all(c['rejected'] for c in result['checks'])
        assert path.read_bytes() == record.encoded(result)
        print({'status': 'PASS', 'negative_receipt_checks': 8, 'corruptions_reexecuted': False})
        return
    # This module resolves to the correction wrapper,whose numerical audit is
    # the unchanged independent half-plane algorithm,not the primary model.
    import audit
    original = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    g = next(i for i, x in enumerate(original['groups']) if x['refuted'][2])
    empty = next(i for i, x in enumerate(original['groups']) if x['candidates'] == 0)
    changes = [
        ('missing-lag-role', lambda d: d['groups'].pop()),
        ('rewritten-clock-count', lambda d: d['counts'].update(clock_excluded=0)),
        ('empty-role-promoted', lambda d: d['groups'][empty].update(eligible=1)),
        ('erased-first-refutation', lambda d: d['groups'][g]['first_refuted_start'].__setitem__(2, None)),
        ('false-additional-exclusion', lambda d: d['window_budget_screens'][0].update(additional_to_old_shape=True)),
        ('wrong-mask-meaning', lambda d: d['table'].update(mask_definition='bit j=physical RC validated')),
        ('global-realization-promotion', lambda d: d.update(global_trace_realization_established=True)),
        ('physical-validation-promotion', lambda d: d.update(physical_validation=True))]
    checks = []
    for name, mutation in changes:
        fake = copy.deepcopy(original)
        mutation(fake)
        assert fake != original
        try:
            audit.verify(fake, FREEZE)
        except (AssertionError, ValueError) as e:
            checks.append({'case': name, 'rejected': True, 'exception': type(e).__name__,
                'structured_errors': [{'code': 'independent_full_report_audit_refused', 'case': name}]})
        else:
            raise ValueError('corruption admitted:' + name)
        print({'case': name, 'rejected': True}, flush=True)
    result = {'status': 'PASS', 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY,
        'audit_sha256': AUDIT, 'positive_baseline': 'pinned independently audited first report',
        'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'exceptions_counted': ['AssertionError', 'ValueError'], 'source_or_outcome_files_mutated': False}
    record.write(path, result)


def contracts(check=False):
    sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    path = OUT / 'quartet-moment-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = str(STAGE.relative_to(OWNER)) + '/'
    parent = record.load(OWNER / 'docs/results/2026/11-19/passive-relaxation-study.artifact.json')['artifact_id']
    units = {'voltage': 'V', 'time': 'h', 'source_index': '1', 'refutation_mask': '1'}
    limitations = record.load(OUT / 'quartet-moment-analysis.json')['limitations']
    checks, artifacts = [], []

    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'quartet_moment_units', 'path': 'units'})
        return found

    entries = [('freeze', prefix + 'freeze.json'), ('study', prefix + 'results/study.json'),
        ('audit', prefix + 'results/audit.json'), ('candidate-table', prefix + 'results/quartets.csv.gz'),
        ('analysis', 'docs/results/2026/11-20/quartet-moment-analysis.json'), ('protocol', prefix + 'protocol.json'),
        ('inputs', prefix + 'inputs.json'), ('source-binding', 'successors/quartet-moment-v1/source-binding.json')]
    for label, payload in entries:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:quartet-moment:1.0.1:' + label,
            'project_id': 'EN-02', 'artifact_type': 'PositiveSpectrumNecessaryEvidence',
            'producer_version': 'sha256:' + FREEZE, 'payload_schema': 'en02/quartet-moment/' + label + '/1.0.1',
            'payload_path': payload, 'payload_sha256': record.sha(OWNER / payload), 'units': dict(units),
            'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': ['successors/quartet-moment-v1/reference.md', prefix + 'deviation.md', 'https://arxiv.org/abs/1701.04246'],
                'parent_artifact_ids': [parent]}, 'limitations': limitations}
        assert not errors(obj), errors(obj)
        target = OUT / ('quartet-moment-' + label + '.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['payload-hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'payload-hash':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['voltage'] = 'mV'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts,
        'structured_tamper_refusals': len(checks), 'checks': checks,
        'scope': 'Generic schema,payload bytes,producer identity and declared unit profile;no transitive semantic validation or consumer admission.',
        'new_dataset_issued': False, 'FND_source_changed': False, 'physical_validation': False}
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['negative', 'contracts'])
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    globals()[a.mode](a.check)
