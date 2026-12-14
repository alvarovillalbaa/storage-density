"""Complete finite-wall certificate mutations and bounded typed FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/finite-wall-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_finite_wall import pins, analyze


def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, ArithmeticError, KeyError, IndexError, TypeError) as exc:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'finite_interface_certificate_refused', 'message': str(exc)}]}
    raise AssertionError('forgery admitted: '+label)


def negative(check=False):
    scientific = pins()
    r = record.load(STAGE/'results/study.json')
    sources, cache = record.source(), {}
    verified = audit.evaluate(r, scientific['freeze.json'], sources, cache)
    assert verified['counts'] == r['counts'] and len(cache) == 4
    finite = next(i for i, x in enumerate(r['roles']) if x['endpoint'] is not None)
    crossing = next(i for i, x in enumerate(r['old_quantile_roles']) if x['depth_to_quantile_ratio'] is not None)
    changes = [
        ('missing-width-role', lambda x: x['roles'].pop()),
        ('missing-old-quantile-role', lambda x: x['old_quantile_roles'].pop()),
        ('missing-root-refinement', lambda x: x['refinements'].pop()),
        ('coarse-root-promoted', lambda x: x['refinements'][0].update(refined_a=x['refinements'][0]['source_a'])),
        ('false-bulk-minimum', lambda x: x['refinements'][0].update(minimum=['0', '0'])),
        ('old-minimum-overwrite', lambda x: x['refinements'][0].update(source_minimum_preserved=False)),
        ('false-root-endpoint', lambda x: x['roles'][finite]['endpoint'].update(lower_composition=['0', '1/2'])),
        ('false-amplitude', lambda x: x['roles'][finite]['endpoint'].update(amplitude_interval=['0', '0'])),
        ('false-root-residual', lambda x: x['roles'][finite]['endpoint'].update(left_residual=['0', '0'])),
        ('root-search-counter-overflow', lambda x: x['roles'][finite]['endpoint'].update(bisection_iterations=81)),
        ('stationary-becomes-global', lambda x: x['roles'][finite]['endpoint'].update(global_minimum_claimed=True)),
        ('false-period-computation', lambda x: x['roles'][finite]['endpoint'].update(numeric_period_or_stiffness_computed=True)),
        ('optimistic-width', lambda x: x['roles'][finite].update(width_over_epsilon=['0', '0'])),
        ('erased-inflation', lambda x: x['roles'][finite].update(finite_to_wall_width_ratio=['1', '1'])),
        ('false-universal-bound', lambda x: x['roles'][finite].update(universal_ratio_upper=['1', '1'])),
        ('zero-depth-as-finite-orbit', lambda x: x['roles'][0].update(status='FINITE_NEUMANN_STATIONARY_WIDTH')),
        ('wrong-depth-fraction', lambda x: x['roles'][finite].update(rho='1')),
        ('duplicate-width-role', lambda x: x['roles'].__setitem__(1, copy.deepcopy(x['roles'][0]))),
        ('changed-old-card-hash', lambda x: x['old_quantile_roles'][crossing].update(old_card_sha256='0'*64)),
        ('changed-old-stiffness', lambda x: x['old_quantile_roles'][crossing].update(old_fundamental_b_interval=['0', '0'])),
        ('old-classification-promotion', lambda x: x['old_quantile_roles'][crossing].update(old_classification_rewritten=True)),
        ('false-old-applicability-bound', lambda x: x['old_quantile_roles'][crossing].update(depth_to_quantile_ratio=['0', '0'])),
        ('physical-width-promotion', lambda x: x['roles'][finite].update(physical_width_identified=True)),
        ('physical-validation', lambda x: x.update(physical_validation=True)),
        ('native-admission', lambda x: x.update(native_admission=True)),
        ('global-minimum-promotion', lambda x: x.update(all_positive_stiffness_global_minimum_claimed=True)),
        ('new-period-promotion', lambda x: x.update(new_period_or_stiffness_computation=True)),
        ('wrong-state-count', lambda x: x['counts'].update(old_state_labels=1469)),
        ('wrong-source-state-hash', lambda x: x.update(source_states_sha256='0'*64)),
        ('wrong-units', lambda x: x['units'].update(width_over_epsilon='nm')),
        ('erased-limitations', lambda x: x.update(limits=[])),
        ('wrong-parent-pin', lambda x: x['parent_pins'].update({'successors/interface-profile-v1/results/study.json': '0'*64}))]
    checks = []
    for label, mutate in changes:
        fake = copy.deepcopy(r)
        mutate(fake)
        checks.append(refused(label, lambda: audit.evaluate(fake, scientific['freeze.json'], sources, cache)))
        print(record.encoded({'mutation_checked': label, 'count': len(checks)}).decode(), end='', flush=True)
    value = {'status': 'PASS', 'whole_record_refusals': len(checks), 'checks': checks,
        'positive_complete_domain_audit_recomputed': True, 'source_and_verified_numeric_node_cache_reused': True,
        'all_quadrature_and_endpoint_checks_recomputed_per_mutation': True,
        'checker_sha256': record.sha(Path(__file__)), 'scientific_pins': scientific, 'physical_validation': False}
    target = OUT/'finite-wall-negative.json'
    if check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)
    print(record.encoded({'status': 'PASS', 'whole_record_refusals': len(checks)}).decode(), end='')


def graph(lineage):
    assert lineage == analyze()[2]
    for binding in lineage['bindings'].values():
        assert record.sha(record.child(OWNER, binding['path'])) == binding['sha256']
    return {'transitive_payloads_reopened': len(lineage['bindings']), 'old_integrand_nodes_reused': 8196}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    scientific = pins()
    p = record.checked(scientific['freeze.json'])
    target = OUT/'finite-wall-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    lineage = record.load(OUT/'finite-wall-lineage.json')
    reopened = graph(lineage)
    prefix = 'successors/finite-wall-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('protocol', prefix+'protocol.json'), ('study', prefix+'results/study.json'),
        ('audit', prefix+'results/audit.json'), ('analysis', 'docs/results/2026/11-22/finite-wall-analysis.json'),
        ('lineage', 'docs/results/2026/11-22/finite-wall-lineage.json'), ('widths', 'docs/results/2026/11-22/finite-wall-widths.csv'),
        ('endpoints', 'docs/results/2026/11-22/finite-wall-endpoints.csv')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != p['units']:
            found.append({'code': 'finite_interface_units_refused', 'path': 'units'})
        return found
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:finite-wall:1.0.0:'+label, 'project_id': 'EN-02',
            'artifact_type': 'FiniteStationaryInterfaceWidth', 'producer_version': 'sha256:'+scientific['freeze.json'],
            'payload_schema': 'en02/finite-wall/'+label+'/1.0.0', 'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload),
            'units': p['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+scientific['freeze.json'],
                'source_refs': ['urn:sha256:'+record.PINS['successors/interface-profile-v1/results/study.json']], 'parent_artifact_ids': []},
            'limitations': p['limits']+['FND checks structure and bytes,not scientific validity,authenticity or downstream admission.']}
        assert not errors(obj), errors(obj)
        path = OUT/('finite-wall-'+label+'.artifact.json')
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
                fake['units']['width_over_epsilon'] = 'nm'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for key in ['source_integrand_0', 'successors/stationary-branch-v1/results/study.json', 'successors/interface-profile-v1/results/study.json']:
        fake = copy.deepcopy(lineage)
        fake['bindings'][key]['sha256'] = '0'*64
        graph_checks.append(refused(key, lambda: graph(fake)))
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
        'structured_tamper_refusals': len(checks), 'source_graph': reopened, 'graph_checks': graph_checks,
        'transitive_refusals': len(graph_checks), 'FND_source_changed': False, 'physical_validation': False}
    if check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'tamper_refusals': len(checks)}).decode(), end='')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
