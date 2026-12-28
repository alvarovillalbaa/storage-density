"""Whole-report scientific refusals and portable exact certificate envelopes."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/normalized-spectrum-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from analyze_normalized_spectrum import FREEZE, STUDY, AUDIT


def numerical(x):
    return next(r for r in x['cases'] if r['rounds'])


def negative(check=False):
    p = record.checked(FREEZE)
    d = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY and audit.verify(d, p)['status'] == 'PASS'
    mutations = [
        ('missing-role', lambda x: x['cases'].pop()),
        ('physical-parameter-promotion', lambda x: x['limits'].update(physical_RC_parameters_identified=True)),
        ('floating-discovery-replay-forgery', lambda x: x.update(floating_discovery_replayed=True)),
        ('source-role-forgery', lambda x: x['cases'][0].update(canonical_time_voltage_sha256='0' * 64)),
        ('parent-bound-forgery', lambda x: x['cases'][0].update(parent_bounds_V=['0', '0'])),
        ('negative-primal-mass', lambda x: numerical(x)['rounds'][0]['proposal']['masses_V'].__setitem__(0, '-1')),
        ('closure-mode-admitted-as-finite', lambda x: numerical(x)['rounds'][0]['certificate']['primal']['finite_modes'][0].update(finite_x='0')),
        ('truncated-full-point-primal', lambda x: numerical(x)['rounds'][0]['certificate']['primal']['prediction_enclosures'].pop()),
        ('infinite-rate-tail-erased', lambda x: numerical(x)['rounds'][0]['certificate']['cover']['breakpoints_x'].pop()),
        ('negative-repair-bound', lambda x: numerical(x)['rounds'][0]['certificate']['cover'].update(B_upper='-1')),
        ('raw-weight-sum-forgery', lambda x: numerical(x)['rounds'][0]['proposal'].update(raw_signed_weights=[[0, '1']])),
        ('all-rate-objective-forgery', lambda x: numerical(x)['rounds'][0]['certificate'].update(all_rate_error_lower_V='1')),
        ('boundary-exclusion-erased', lambda x: next(r for r in x['cases'] if r['status'] == 'BOUNDARY_NONATTAINMENT_EXCLUSION')['strict_boundary'].update(nonattainment_exclusion=False)),
        ('boundary-promoted-to-positive-gap', lambda x: next(r for r in x['cases'] if r['status'] == 'BOUNDARY_NONATTAINMENT_EXCLUSION').update(status='REFUTED_ALL_POSITIVE_RATES'))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(d)
        mutate(fake)
        try:
            audit.verify(fake, p)
        except (AssertionError, ValueError, KeyError, IndexError, TypeError) as e:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'Normalized_spectrum_certificate_refused', 'message': str(e)}]})
        else:
            raise AssertionError('forgery admitted: ' + label)
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'positive_complete_independent_audit': True,
        'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT}
    path = OUT / 'normalized-spectrum-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'complete_report_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    path = OUT / 'normalized-spectrum-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    units = {'time': 'h', 'voltage': 'V', 'normalized_rate_x': '1', 'normalized_mass': 'V', 'dual_weight': '1'}
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'Normalized_spectrum_units_refused', 'path': 'units'})
        return found
    prefix = 'successors/normalized-spectrum-v1/'
    payloads = [('freeze', prefix + 'freeze.json'), ('source-binding', prefix + 'source-binding.json'),
        ('study', prefix + 'results/study.json'), ('audit', prefix + 'results/audit.json'),
        ('analysis', 'docs/results/2026/11-20/normalized-spectrum-analysis.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:normalized-spectrum:1.0.0:' + label, 'project_id': 'EN-02',
            'artifact_type': 'FinitePositiveSpectrumThresholdCertificate', 'producer_version': 'sha256:' + FREEZE,
            'payload_schema': 'en02/normalized-spectrum/' + label + '/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER / payload), 'units': dict(units), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': ['urn:sha256:' + FREEZE], 'parent_artifact_ids': []},
            'limitations': ['All18exposed CSVcurves and old parent certificates are reused;no new measurement,physical specimen or protected holdout. Eight old closed proofs are accepted pinned evidence,not globally recomputed.',
                'Every new primal uses finite positive rates and every retained source point. Closure modes exist in discovery only;very slow modes may imply extreme nonphysical amplitudes/intercepts. No physical RC,equilibrium,calibrated1mVaccuracy,chemistry or pack inference.',
                'Every continuous finite/infinite rate cover supports a mathematical positive-mixture lower bound. Open repair gaps remain valid conservative bounds,not global minimax convergence. Boundary nonattainment is distinct from a strict positive error gap.',
                'Exact certificate replay reuses captured proposals. Floating discovery is not rerun or claimed cross-runtime identical. Written model,Fraction library,source parsers and accepted old proofs are shared;no formal proof checker or independent physical validation.',
                'No source clock/value or earlier outcome overwritten,native admission,hardware,operation,publication,installation or recovered-laptop merge. FND validates structure/bytes,not physical truth.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('normalized-spectrum-' + label + '.artifact.json')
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
