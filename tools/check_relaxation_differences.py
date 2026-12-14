"""Whole-report refusals and version/unit-bound FND-derived artifacts."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/relaxation-differences-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import records
import audit
FREEZE = '526a7cac27fb8b2dbe7345fbd4fe15fff5adb40a833156ae38f1d5d0a2e6b3c4'


def negative(check=False):
    original = records.load(STAGE / 'results/study.json')
    mutations = [
        ('missing-source-trace', lambda d: d['source_traces'].pop()),
        ('missing-group', lambda d: d['groups'].pop()),
        ('erased-group-bound', lambda d: next(r for r in d['groups'] if r['maximum_necessary_error_V'] != '0').update(maximum_necessary_error_V='0')),
        ('forged-margin-digest', lambda d: d['groups'][0].update(ordered_margin_sha256='0' * 64)),
        ('nominal-clock-coefficients', lambda d: d['groups'][0]['critical_witness'].update(normalized_signed_coefficients=['1/8', '-3/8', '3/8', '-1/8'])),
        ('wrong-source-index', lambda d: d['groups'][0]['critical_witness']['source_indices'].__setitem__(0, 1000)),
        ('erased-parent-bound', lambda d: d['windows'][0].update(parent_shape_minimum_error_V='0')),
        ('false-stronger-result', lambda d: d['windows'][0].update(strictly_stronger_than_parent=True)),
        ('inflated-budget', lambda d: d['budget_screens'][0].update(allowance_V='1')),
        ('false-new-refusal', lambda d: d['budget_screens'][0].update(newly_refuted_after_parent_shape_pass=True)),
        ('counterexample-admitted', lambda d: d['authored_counterexample'].update(positive_RC_exact_interpolant_possible=True)),
        ('RC-existence-promotion', lambda d: d.update(passive_RC_existence_established=True))]
    checks = []
    audit.verify(original, FREEZE)
    for label, mutate in mutations:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert fake != original, label
        try:
            audit.verify(fake, FREEZE)
        except (AssertionError, ValueError, KeyError) as error:
            checks.append({'case': label, 'rejected': True, 'exception_type': type(error).__name__})
        else:
            raise AssertionError('forgery accepted:' + label)
        print({'rejected': label}, flush=True)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
              'checker_sha256': records.sha(Path(__file__)), 'study_sha256': records.sha(STAGE / 'results/study.json')}
    path = OUT / 'relaxation-differences-negative.json'
    if check:
        assert path.read_bytes() == records.encoded(result)
    else:
        records.write(path, result)


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    records.checked(FREEZE)
    path = OUT / 'relaxation-differences-fnd.json'
    created = records.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    specs = [('freeze', STAGE / 'freeze.json'), ('source-binding', STAGE / 'source-binding.json'),
             ('study', STAGE / 'results/study.json'), ('audit', STAGE / 'results/audit.json'),
             ('analysis', OUT / 'relaxation-differences-analysis.json')]
    units = {'voltage': 'V', 'uniform_error': 'V', 'time': 'h', 'normalized_coefficient': '1', 'source_index': '1'}
    artifacts, checks = [], []
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found += [{'code': 'relaxation_difference_units', 'path': 'units'}]
        return found
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:relaxation-differences:1.0.0:' + name, 'project_id': 'EN-02',
               'artifact_type': 'PositiveModeNecessaryEvidence', 'producer_version': 'sha256:' + FREEZE,
               'payload_schema': 'en02/relaxation-differences/' + name + '/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
               'payload_sha256': records.sha(payload), 'units': units, 'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE, 'source_refs': ['urn:sha256:' + FREEZE], 'parent_artifact_ids': []},
               'limitations': ['Selected third/fourth divided differences at exact printed times are necessary only for same-sign nonnegative exponential amplitudes;passivity alone does not imply them.',
                   'All18exposed traces,54overlapping windows,324groups and232146stencils retained;no bound or budget classification improves over the accepted parent shape optimum.',
                   'The single-halfspace bound is sharp,its maximum is not a joint RC optimum. Passing selected restrictions establishes neither a positive spectrum nor equilibrium.',
                   'Inherited source/shape verification is shared;new barycentric and Newton arithmetic differ. Source clocks,metrology,conditioning and physical cause remain unauthenticated.',
                   'No new measurement,independent holdout,physical uncertainty,material/chemical/pack inference,hardware or operating authority. FND identity validation is not scientific or physical validation.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('relaxation-differences-' + name + '.artifact.json')
        if check:
            assert target.read_bytes() == records.encoded(obj)
        else:
            records.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': records.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['uniform_error'] = 'K'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks, 'structured_tamper_refusals': len(checks),
              'new_observation_dataset_claimed': False, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert path.read_bytes() == records.encoded(result)
    else:
        records.write(path, result)
    print({'status': 'PASS', 'FND_artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['negative', 'contracts'])
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    globals()[args.mode](args.check)
