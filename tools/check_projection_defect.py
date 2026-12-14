"""Complete report-reconstruction refusals and derived FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_projection_defect import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record


def emit(name, value, check):
    path = OUT/('projection-defect-'+name+'.json')
    if check:
        assert path.read_bytes() == record.encoded(value)
    else:
        record.write(path, value)


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    original = record.load(STAGE/'results/study.json')
    accepted = domain.evaluate(original, FREEZE, STUDY, p)
    assert record.encoded(accepted) == (STAGE/'results/audit.json').read_bytes()
    i = next(i for i, r in enumerate(original['roles']) if Q(r['projection_deficit_interval'][0]) > 0)
    changes = [
        ('sharp-identity-removed', lambda d: d.update(sharp_projection_deficit_identity_proven=False)),
        ('sharp-value-numeric-claim', lambda d: d.update(sharp_projection_deficit_value_numerically_computed=True)),
        ('global-failure-claim', lambda d: d.update(global_fundamental_failure_proven=True)),
        ('new-global-certificate-claim', lambda d: d.update(new_global_fundamental_certificate=True)),
        ('old-label-reclassification', lambda d: d.update(old_global_labels_reclassified=True)),
        ('kinetic-stability-claim', lambda d: d.update(kinetic_stability_proven=True)),
        ('physical-validation', lambda d: d.update(physical_validation=True)),
        ('native-admission', lambda d: d.update(native_or_consumer_admission=True)),
        ('measurement', lambda d: d.update(new_measurements=1)),
        ('source-b-interval', lambda d: d['roles'][i]['source_b_interval'].__setitem__(0, '0')),
        ('physical-energy-unit', lambda d: d['units'].update(free_energy='J')),
        ('parent-pin', lambda d: d['parent_pins']['finite-scale-v1'].__setitem__('results/study.json', '0'*64)),
        ('source-jobs-join', lambda d: d.update(source_jobs_sha256='0'*64)),
        ('infinite-limit-omitted', lambda d: d['infinite_limits'].pop()),
        ('absent-card-omitted', lambda d: d['legacy_no_orbit_cards'].pop()),
        ('role-omitted', lambda d: d['roles'].pop()),
        ('nested-integer-boolean', lambda d: d['roles'][0].update(role_id=False)),
        ('source-job-identity', lambda d: d['roles'][i].update(source_job_sha256='0'*64)),
        ('effective-excess', lambda d: d['roles'][i]['effective_excess_interval'].__setitem__(1, '0')),
        ('effective-interaction', lambda d: d['roles'][i].update(effective_interaction_for_uniform_upper='2')),
        ('binodal-root', lambda d: d['roles'][i]['effective_binodal_amplitude_interval'].__setitem__(0, '0')),
        ('bulk-depth', lambda d: d['roles'][i]['effective_bulk_depth_interval'].__setitem__(1, '0')),
        ('quartic-upper', lambda d: d['roles'][i].update(quartic_projection_deficit_upper='0')),
        ('deficit-lower', lambda d: d['roles'][i]['projection_deficit_interval'].__setitem__(0, '0')),
        ('deficit-upper', lambda d: d['roles'][i]['projection_deficit_interval'].__setitem__(1, '0')),
        ('false-positive-global-gap', lambda d: d['roles'][i]['fundamental_global_energy_gap_interval'].__setitem__(0, '1')),
        ('symmetry-norm-upper', lambda d: d['roles'][i].update(even_component_L2_squared_upper_for_global_minimizer='0')),
        ('cosine-amplitude', lambda d: d['roles'][i].update(cosine_squared_amplitude='0')),
        ('cosine-energy', lambda d: d['roles'][i]['cosine_energy_minus_uniform_interval'].__setitem__(1, '0')),
        ('wrong-rescaled-stiffness', lambda d: d['roles'][i]['scaled_stiffness_interval'].__setitem__(0, '0')),
        ('false-global-status', lambda d: d['roles'][i].update(status='EXACT_GLOBAL_MINIMUM_BY_PARENT')),
        ('counts-forged', lambda d: d['counts'].update(period_jobs=0))]
    assert len(changes) == 32
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert record.encoded(fake) != record.encoded(original)
        try:
            domain.evaluate(fake, FREEZE, STUDY, p)
        except ValueError as e:
            checks.append({'case': name, 'rejected': True, 'scope': 'complete_secondary_reconstruction_per_mutation',
                'structured_errors': [{'code': 'projection_defect_domain_rejection', 'message': str(e)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value = {'status': 'PASS', 'complete_report_refusals': len(checks), 'checks': checks,
        'positive_complete_secondary_reconstruction_recomputed': True, 'complete_reconstruction_per_mutation': True,
        'accepted_scalar_log_cache_may_be_reused': True, 'checker_sha256': record.sha(Path(__file__)),
        'study_sha256': STUDY, 'audit_sha256': AUDIT, 'exceptions_counted': ['ValueError'], 'physical_validation': False}
    emit('negative', value, check)
    print({'status': 'PASS', 'complete_report_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    scale, reflection = record.parents()
    assert len(scale['jobs']) == 67
    path = OUT/'projection-defect-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parent = record.load(OUT/'finite-scale-study.artifact.json')['artifact_id']
    refs = ['urn:sha256:'+pin for pins in record.PINS.values() for pin in pins.values()]
    refs += ['urn:sha256:'+record.sha(STAGE/'source-binding.json')]
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
        ('analysis', OUT/'projection-defect-analysis.json'), ('lineage', OUT/'projection-defect-lineage.json'),
        ('roles', OUT/'projection-defect-roles.csv'), ('witnesses', OUT/'projection-defect-witnesses.csv'),
        ('limits', OUT/'projection-defect-limits.csv'), ('absences', OUT/'projection-defect-absences.csv'),
        ('source-binding', STAGE/'source-binding.json')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for key, value in [('units', p['units']), ('producer_version', 'sha256:'+FREEZE), ('evidence_class', 'derived')]:
            if obj[key] != value:
                found.append({'code': 'projection_defect_'+key, 'path': key})
        if obj['provenance']['source_refs'] != refs or obj['provenance']['parent_artifact_ids'] != [parent]:
            found.append({'code': 'projection_defect_source_graph', 'path': 'provenance'})
        return found
    artifacts, checks, graph = [], [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:projection-defect:1.0.0:'+name, 'project_id': 'EN-02',
            'artifact_type': 'AuthoredRegularSolutionGlobalGapEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'en02/projection-defect/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': refs,
                'parent_artifact_ids': [parent]}, 'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        target = OUT/('projection-defect-'+name+'.artifact.json')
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
                fake['units']['free_energy'] = 'J'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
        if name == 'study':
            for kind in ['source', 'parent', 'evidence-class']:
                fake = copy.deepcopy(obj)
                if kind == 'source':
                    fake['provenance']['source_refs'][0] = 'urn:sha256:'+'0'*64
                elif kind == 'parent':
                    fake['provenance']['parent_artifact_ids'] = []
                else:
                    fake['evidence_class'] = 'empirical'
                found = errors(fake)
                assert found
                graph.append({'tamper': kind, 'rejected': True, 'structured_errors': found})
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'source_graph_refusals': graph, 'parent_payloads_reopened': 8,
        'source_binding_files_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'source_period_jobs_rejoined': 67, 'source_ref_count': len(refs),
        'FND_source_changed': False, 'new_measurements': 0, 'native_or_consumer_admission': False, 'physical_validation': False}
    emit('fnd', value, check)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks), 'source_graph_refusals': len(graph)})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
