"""Actual profile-report refusals and portable exact-certificate envelopes."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/mode-rate-profile-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from analyze_mode_rate_profile import FREEZE, STUDY, AUDIT


def negative(check=False):
    p = record.checked(FREEZE)
    d = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    positive = record.load(STAGE / 'results/audit.json')
    assert positive['status'] == 'PASS' and positive['counts'] == d['counts']
    def finite(x):
        return next(s for r in x['profiles'] for s in [r['lower'], r['upper']] if s['status'] == 'BOUNDARY_ENCLOSED')
    mutations = [
        ('wrong-version', lambda x: x.update(version='unversioned')),
        ('physical-parameter-promotion', lambda x: x['limits'].update(physical_RC_identified=True)),
        ('floating-discovery-replay-forgery', lambda x: x.update(floating_discovery_replayed=True)),
        ('empty-profile-cohort', lambda x: x.update(profiles=[])),
        ('duplicate-mode-role', lambda x: x['profiles'].__setitem__(1, copy.deepcopy(x['profiles'][0]))),
        ('source-digest-forgery', lambda x: x['profiles'][0].update(canonical_time_voltage_sha256='0' * 64)),
        ('negative-mass', lambda x: x['profiles'][0].update(mass_V='-1')),
        ('closure-admitted-as-current-finite-rate', lambda x: x['profiles'][0].update(current_x='0')),
        ('understated-full-endpoint-error', lambda x: x['profiles'][0]['baseline'].update(error_upper_V='0')),
        ('closure-kind-forgery', lambda x: x['profiles'][0]['lower']['closure'].update(kind='FINITE')),
        ('false-closure-feasibility', lambda x: x['profiles'][0]['lower']['closure'].update(feasible=not x['profiles'][0]['lower']['closure']['feasible'])),
        ('outer-exclusion-margin-forgery', lambda x: finite(x)['attempts'][0]['outer'].update(margin_lower_V='1', excluded=True)),
        ('simultaneous-parameter-box-forgery', lambda x: x['profiles'][0].update(simultaneous_parameter_box=True)),
        ('profile-classification-forgery', lambda x: x['profiles'][0].update(status='PHYSICAL_RATE_IDENTIFIED'))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(d)
        mutate(fake)
        try:
            audit.verify(p, fake)
        except (AssertionError, ValueError, KeyError, IndexError, TypeError, StopIteration) as e:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'Mode_rate_profile_certificate_refused', 'message': str(e)}]})
        else:
            raise AssertionError('forgery admitted: ' + label)
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'pinned_complete_independent_audit': True,
        'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT}
    path = OUT / 'mode-rate-profile-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'complete_report_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    path = OUT / 'mode-rate-profile-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    units = {'time': 'h', 'voltage': 'V', 'normalized_rate_x': '1', 'normalized_mass': 'V'}
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'Mode_rate_profile_units_refused', 'path': 'units'})
        return found
    prefix = 'successors/mode-rate-profile-v1/'
    payloads = [('freeze', prefix + 'freeze.json'), ('source-binding', prefix + 'source-binding.json'),
        ('study', prefix + 'results/study.json'), ('audit', prefix + 'results/audit.json'),
        ('analysis', 'docs/results/2026/11-20/mode-rate-profile-analysis.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:mode-rate-profile:1.0.0:' + label, 'project_id': 'EN-02',
            'artifact_type': 'ConditionalNormalizedRateProfileCertificate', 'producer_version': 'sha256:' + FREEZE,
            'payload_schema': 'en02/mode-rate-profile/' + label + '/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER / payload), 'units': dict(units), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': ['urn:sha256:' + FREEZE], 'parent_artifact_ids': []},
            'limitations': ['All 18 exposed curves and all accepted parent certificates are reused. No new measurement, physical specimen, independent holdout or calibrated uncertainty.',
                'Each of 68 modes varies alone at fixed normalized mass, other normalized coefficients and offset. Original amplitude and asymptote change. Profiles are not a simultaneous parameter box or exclusions for joint refits.',
                'New endpoint bounds hold at retained source points only. Zero/infinite closures prove positive finite rays but are not finite primal modes. Brackets are numerical enclosures, not statistical or physical intervals.',
                'Parent full-point prediction enclosures are pinned accepted proof, not globally recomputed. Primary and independent ratio bounds recompute the selected mode and every new endpoint/exclusion. Captured floating proposals are replay inputs, not reproduced discovery.',
                'No physical RC, equilibrium, chemistry, pack or native parameter admission. No operating authority, hardware, source export, fresh installation, publication or recovered-laptop merge. FND verifies structure and bytes, not physical truth.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('mode-rate-profile-' + label + '.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['normalized_mass'] = 'ohm'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'FND_source_changed': False, 'physical_validation': False, 'new_measurements': 0}
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    globals()[a.mode](a.check)
