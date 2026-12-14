"""Complete report corruption controls and FND integrity for bulk equilibrium."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/regular-solution-v1'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
FREEZE = '4d1e811df13be49d56d9dd68d63f1920b6a12dc69ab93d941e5cbd644bb5299f'


def negative(check=False):
    original = record.load(STAGE/'results/study.json'); audit.validate(original, FREEZE)
    phase = next(i for i, p in enumerate(original['profiles']) if p['binodal'] is not None)
    state = next(i for i, p in enumerate(original['states']) if p['location'] == 'TWO_PHASE_LEVER_RULE')
    mutations = [('missing-state', lambda d: d['states'].pop()), ('missing-work', lambda d: d['work'].pop()),
        ('false-convex-profile', lambda d: d['profiles'][phase].update(status='CONVEX_HOMOGENEOUS')),
        ('binodal-endpoint', lambda d: d['profiles'][phase]['binodal'][0].__setitem__(0, record.Q(0))),
        ('minimum-energy', lambda d: d['profiles'][phase]['minimum_certificate'].update(minimum_free_energy=[record.Q(0)]*2)),
        ('curvature-sign', lambda d: d['states'][state].update(curvature_status='ZERO')),
        ('gap-erasure', lambda d: d['states'][state].update(convexification_gap=[record.Q(0)]*2)),
        ('lever-conservation', lambda d: d['states'][state]['lever_endpoint_checks'][0].update(composition_residual=record.Q(1))),
        ('voltage-sign', lambda d: d['states'][0].update(homogeneous_reduced_voltage=[record.Q(0)]*2)),
        ('false-work-zero', lambda d: next(w for w in d['work'] if w['change_status'] != 'ZERO').update(equilibrium_minus_homogeneous=[record.Q(0)]*2)),
        ('work-sign', lambda d: next(w for w in d['work'] if w['change_status'] == 'POSITIVE').update(change_status='NEGATIVE')),
        ('physical-promotion', lambda d: d.update(physical_chemistry_or_OCV_identified=True))]
    checks = []
    for label, mutate in mutations:
        obj = copy.deepcopy(original); mutate(obj)
        try: audit.validate(obj, FREEZE)
        except ValueError as e: checks.append({'case': label, 'rejected': True, 'reason': str(e)})
        else: raise AssertionError('forgery accepted:'+label)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'primary_thermodynamic_module_imported': False, 'study_sha256': record.sha(STAGE/'results/study.json')}
    path = OUT/'regular-solution-negative-reports.json'
    if check: assert path.read_bytes() == record.encoded(result)
    else: record.write(path, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    receipt = OUT/'regular-solution-fnd.json'; created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads = [('freeze', 'successors/regular-solution-v1/freeze.json'), ('source-binding', 'successors/regular-solution-v1/source-binding.json'),
        ('study', 'successors/regular-solution-v1/results/study.json'), ('audit', 'successors/regular-solution-v1/results/audit.json'),
        ('analysis', 'docs/results/2026/11-19/regular-solution-analysis.json')]
    checks = []; envelopes = []
    def errors(obj): return validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:regular-solution:1.0.0:'+label, 'project_id': 'EN-02',
            'artifact_type': 'BulkIntercalationEquilibriumEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'en02/regular-solution/'+label+'/1.0.0', 'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload),
            'units': {'composition': '1', 'interaction': '1', 'free_energy': 'RT_per_mol_sites', 'potential': 'RT_per_mol_inserted', 'reduced_voltage': '1', 'shape_work': 'NRT'},
            'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': ['Authored dimensionless bulk regular-solution model;no material coefficient,temperature,reference voltage,site inventory or physical observations selected.',
                'The global convex envelope neglects gradients,interfaces,elastic strain,particle size,surface effects,finite current and kinetics. Reduced plateau is not a calibrated cell OCV or hysteresis model.',
                'Shape work differences reflect different endpoint-state assumptions;no usable Wh/kg,efficiency,chemistry ranking,pack/thermal/lifetime coupling or operating authority follows.',
                'FND validates structure and retained bytes,not formal proof,metrology or physical applicability. Native models and all exposed-data failures remain unchanged.']}
        assert not errors(obj), (label, errors(obj)); path = OUT/('regular-solution-'+label+'.artifact.json')
        if check: assert path.read_bytes() == record.encoded(obj)
        else: record.write(path, obj)
        envelopes.append({'path': path.name, 'sha256': record.sha(path)})
        for kind in ['hash', 'path', 'mutable-producer']:
            d = copy.deepcopy(obj)
            if kind == 'hash': d['payload_sha256'] = '0'*64
            elif kind == 'path': d['payload_path'] = '../escape.json'
            else: d['producer_version'] = 'main'
            found = errors(d); assert found, (label, kind)
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'envelopes': envelopes, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'FND_source_changed': False, 'new_observation_dataset_claimed': False}
    if check: assert receipt.read_bytes() == record.encoded(result)
    else: record.write(receipt, result)
    print({'status': 'PASS', 'artifacts': len(envelopes), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['negative', 'contracts']); p.add_argument('--check', action='store_true'); a = p.parse_args()
    globals()[a.mode](a.check)
