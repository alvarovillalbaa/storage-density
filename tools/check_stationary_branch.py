"""Full-report mutation refusals and explicitly dimensionless FND envelopes."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/stationary-branch-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import record
import audit
from analyze_stationary_branch import FREEZE, STUDY


def negative(check=False):
    original = record.load(STAGE / 'results/study.json')
    # The independently captured full numerical audit is already bound; these
    # mutations exercise its complete-report fail-closed entry point.
    def branch(d):
        return next(r for r in d['cards'] if r['status'] == 'STATIONARY_BRANCH')
    mutations = [
        ('missing-card', lambda d: d['cards'].pop()),
        ('card-order', lambda d: d['cards'].reverse()),
        ('counterfeit-refused-orbit', lambda d: d['cards'][0].update(status='STATIONARY_BRANCH')),
        ('physical-promotion', lambda d: d['limits'].update(physical_validation=True)),
        ('false-mean', lambda d: branch(d).update(mean_exact='1/3')),
        ('global-fundamental-promotion', lambda d: branch(d).update(fundamental_global_minimum_status='GLOBAL_MINIMUM')),
        ('missing-replication', lambda d: branch(d)['replications'].pop()),
        ('replication-gradient-scaling', lambda d: branch(d)['replications'][1].update(b=branch(d)['b'])),
        ('false-global-replica', lambda d: branch(d)['replications'][1].update(global_status='NOT_DETERMINED')),
        ('false-competitor-decrement', lambda d: branch(d)['replications'][1].update(competitor_minus_replica_energy=['0', '0'])),
        ('erased-indeterminate-energy', lambda d: next(r for r in d['cards'] if r.get('numeric_energy_sign') == 'INDETERMINATE').update(numeric_energy_sign='NEGATIVE')),
        ('out-of-domain-knot', lambda d: branch(d)['right_half_knots'][0].update(c=['0', '0']))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(original); mutate(fake)
        try:
            audit.verify(fake, FREEZE, STUDY)
        except (ValueError, KeyError, TypeError) as exc:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'stationary_report_refused', 'message': str(exc)}]})
        else:
            raise AssertionError('forgery admitted: '+label)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY}
    path = OUT / 'stationary-branch-negative-reports.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    receipt = OUT / 'stationary-branch-fnd.json'
    created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/stationary-branch-v1/'
    specs = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'), ('study', prefix+'results/study.json'),
             ('audit', prefix+'results/audit.json'), ('analysis', 'docs/results/2026/11-19/stationary-branch-analysis.json')]
    units = {k: '1' for k in ['interaction', 'composition', 'amplitude', 'coordinate', 'gradient_stiffness', 'average_free_energy', 'energy_difference']}
    def errors(obj):
        result = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            result += [{'code': 'stationary_branch_dimensionless_units', 'path': 'units'}]
        return result
    artifacts, checks = [], []
    for label, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:stationary-branch:1.0.0:'+label, 'project_id': 'EN-02',
            'artifact_type': 'SymmetricStationaryGradientEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'en02/stationary-branch/'+label+'/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER / payload), 'units': dict(units), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': ['Authored dimensionless closed one-dimensional regular-solution functional at mean1/2; exposed parent interactions, not an empirical holdout or new physical samples.',
                'Amplitude-parametrized symmetric zero-mu branches and reflected replications only; no complete finite-domain miscibility map, general stationary solver or dynamical-stability proof.',
                'All eligible fundamentals are below uniform energy by a written branch theorem. Six numerical enclosures remain sign-indeterminate. Fundamental global minimality is not proven; n>=2 replicas have explicit lower-energy stretched competitors.',
                'The independent logarithmic-potential finer-grid check shares equations, monotonicity, Decimal and source records. It is numerical consistency, not a separately certified interval proof or formal proof checking.',
                'No physical size, gradient coefficient, temperature, mobility, time, material, electrode OCV, pack energy, measured validation or operating authority. FND validates payload structure and identity only.']}
        assert not errors(obj), errors(obj)
        path = OUT / ('stationary-branch-'+label+'.artifact.json')
        if check:
            assert path.read_bytes() == record.encoded(obj)
        else:
            record.write(path, obj)
        artifacts.append({'path': path.name, 'sha256': record.sha(path)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['energy_difference'] = 'Wh'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'new_observation_dataset_claimed': False, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert receipt.read_bytes() == record.encoded(result)
    else:
        record.write(receipt, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=['negative', 'contracts']); parser.add_argument('--check', action='store_true')
    args = parser.parse_args(); globals()[args.mode](args.check)
