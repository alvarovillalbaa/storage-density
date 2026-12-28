"""Full-record, admitted job-certificate and container refusals plus local FND."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/finite-scale-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_finite_scale import pins, analyze


def refused(label, boundary, call):
    try:
        call()
    except (AssertionError, ValueError, ArithmeticError, KeyError, IndexError, TypeError) as exc:
        return {'case': label, 'boundary': boundary, 'rejected': True,
            'structured_errors': [{'code': 'finite_spatial_certificate_refused', 'message': str(exc)}]}
    raise AssertionError('forgery admitted: '+label)


def negative(check=False):
    scientific = pins()
    report = record.load(STAGE/'results/study.json')
    tape = record.read_tape(report['tape'])
    sources, cache = record.source(), {}
    positive = audit.evaluate(report, tape, scientific['freeze.json'], sources, cache)
    assert positive['counts'] == report['counts']
    below = next(i for i, x in enumerate(report['jobs'][:48]) if x['global_status'] == 'BELOW_REFLECTION_GATE_CLASS_ONLY')
    old = next(i for i, x in enumerate(report['legacy_roles']) if x['job_id'] is not None)
    changes = [
        ('missing-parent-role', lambda x: x['finite_roles'].pop()),
        ('missing-legacy-role', lambda x: x['legacy_roles'].pop()),
        ('missing-period-job', lambda x: x['jobs'].pop()),
        ('physical-validation', lambda x: x.update(physical_validation=True)),
        ('physical-length', lambda x: x.update(physical_length_identified=True)),
        ('native-admission', lambda x: x.update(native_admission=True)),
        ('wrong-units', lambda x: x['units'].update(unit_domain_width='nm')),
        ('erased-limitations', lambda x: x.update(limits=[])),
        ('false-global-count', lambda x: x['counts']['finite_global_statuses'].update(BELOW_REFLECTION_GATE_CLASS_ONLY=0)),
        ('wrong-source-state-hash', lambda x: x.update(source_states_sha256='0'*64)),
        ('infinite-limit-promoted', lambda x: x['finite_roles'][0].update(finite_positive_b_profile_claimed=True)),
        ('legacy-label-rewritten', lambda x: x['legacy_roles'][old].update(old_classification_rewritten=True)),
        ('below-gate-promoted', lambda x: x['jobs'][below].update(global_status='GLOBAL_MINIMUM_BY_REFLECTION')),
        ('wrong-source-job-hash', lambda x: x['jobs'][0].update(source_sha256='0'*64)),
        ('parent-table-count-confused-with-positive-subset', lambda x: x['counts'].update(finite_source_roles=48))]
    checks = []
    for label, mutate in changes:
        fake = copy.deepcopy(report)
        mutate(fake)
        checks.append(refused(label, 'whole_report', lambda: audit.evaluate(fake, tape, scientific['freeze.json'], sources, cache)))
        print(record.encoded({'mutation_checked': label, 'count': len(checks)}).decode(), end='', flush=True)
    source = next(x for x in sources[0]['roles'] if x['endpoint'] is not None)
    delta = tuple(map(Q, source['endpoint']['amplitude_interval']))
    job, body = report['jobs'][0], tape['jobs'][0]

    def midpoint_only(x):
        a, b = map(Q, x['leaves'][0][2:])
        x['leaves'][0][2:] = [str((a+b)/2)]*2

    job_changes = [
        ('false-endpoint-K', lambda x, y: x['constants'].update(K_min=['0', '0'])),
        ('false-first-derivative-bound', lambda x, y: x['constants'].update(a=['0', '0'])),
        ('false-second-derivative-bound', lambda x, y: x['constants'].update(b=['0', '0'])),
        ('changed-source-amplitude', lambda x, y: x.update(delta=['0', '0'])),
        ('missing-cover-start', lambda x, y: y['leaves'].pop(0)),
        ('cover-hole', lambda x, y: y['leaves'][1].__setitem__(0, y['leaves'][1][1])),
        ('duplicate-cover-leaf', lambda x, y: y['leaves'].append(copy.deepcopy(y['leaves'][0]))),
        ('non-dyadic-cover', lambda x, y: y['leaves'][0].__setitem__(1, '1/3')),
        ('false-local-tolerance', lambda x, y: y['leaves'][0].__setitem__(3, str(2*Q(y['leaves'][0][3])))),
        ('zero-integral', lambda x, y: y['leaves'][0].__setitem__(slice(2, 4), ['0', '0'])),
        ('midpoint-without-remainder', lambda x, y: midpoint_only(y)),
        ('wrong-summed-J', lambda x, y: x.update(J=['1', '1'])),
        ('travel-cycle-factor-two', lambda x, y: x.update(travel_integral=x['reflected_cycle_over_epsilon'])),
        ('cycle-travel-factor-two', lambda x, y: x.update(reflected_cycle_over_epsilon=x['travel_integral'])),
        ('wrong-intrinsic-scale', lambda x, y: x.update(epsilon=['1', '1'])),
        ('wrong-stiffness', lambda x, y: x.update(b=['1', '1'])),
        ('false-strict-amplitude-theorem-flag', lambda x, y: x.update(upper_linear_threshold_strict_by_theory=False)),
        ('wrong-leaf-count', lambda x, y: x.update(leaves=0))]
    for label, mutate in job_changes:
        fake, fake_body = copy.deepcopy(job), copy.deepcopy(body)
        mutate(fake, fake_body)
        checks.append(refused(label, 'post_admission_job_certificate', lambda: audit.job_check(fake, fake_body, job['job_id'], Q(source['w']), delta, source,
            record.load(STAGE/'protocol.json'), cache)))
        print(record.encoded({'mutation_checked': label, 'count': len(checks)}).decode(), end='', flush=True)
    for label, key, value in [('wrong-container-hash', 'gzip_sha256', '0'*64), ('wrong-canonical-hash', 'canonical_sha256', '0'*64),
                              ('wrong-container-size', 'gzip_bytes', 0)]:
        fake = dict(report['tape'])
        fake[key] = value
        checks.append(refused(label, 'container', lambda: record.read_tape(fake)))
    value = {'status': 'PASS', 'targeted_refusals': len(checks), 'cases_by_boundary': {'whole_report': len(changes),
        'post_admission_job_certificate': len(job_changes), 'container': 3}, 'checks': checks,
        'positive_complete_domain_audit_recomputed': True, 'verified_source_and_numeric_cell_cache_reused': True,
        'checks_short_circuit_on_established_refusal': True, 'post_admission_job_mutations_intentionally_exercise_math_beyond_container_hashes': True,
        'checker_sha256': record.sha(Path(__file__)), 'scientific_pins': scientific, 'new_physical_nonexistence_claims': False,
        'physical_validation': False}
    target = OUT/'finite-scale-negative.json'
    if check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)
    print(record.encoded({'status': 'PASS', 'targeted_refusals': len(checks), 'cases_by_boundary': value['cases_by_boundary']}).decode(), end='')


def graph(lineage):
    assert lineage == analyze()[2]
    for binding in lineage['bindings'].values():
        assert record.sha(record.child(OWNER, binding['path'])) == binding['sha256']
    return {'transitive_payloads_reopened': len(lineage['bindings']), 'period_tape_cells': analyze()[0]['source_study_counts']['quadrature_cells']}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    scientific = pins()
    p = record.checked(scientific['freeze.json'])
    target = OUT/'finite-scale-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    lineage = record.load(OUT/'finite-scale-lineage.json')
    reopened = graph(lineage)
    prefix = 'successors/finite-scale-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('protocol', prefix+'protocol.json'), ('study', prefix+'results/study.json'),
        ('audit', prefix+'results/audit.json'), ('tape', prefix+'results/tape.json.gz'),
        ('analysis', 'docs/results/2026/11-22/finite-scale-analysis.json'), ('lineage', 'docs/results/2026/11-22/finite-scale-lineage.json'),
        ('coordinates', 'docs/results/2026/11-22/finite-scale-coordinates.csv'), ('periods', 'docs/results/2026/11-22/finite-scale-periods.csv')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != p['units']:
            found.append({'code': 'finite_spatial_units_refused', 'path': 'units'})
        return found
    artifacts, checks = [], []
    counter_note = analyze()[0]['counter_semantics']
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:finite-scale:1.0.0:'+label, 'project_id': 'EN-02',
            'artifact_type': 'FiniteStationarySpatialScale', 'producer_version': 'sha256:'+scientific['freeze.json'],
            'payload_schema': 'en02/finite-scale/'+label+'/1.0.0', 'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload),
            'units': p['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+scientific['freeze.json'],
                'source_refs': ['urn:sha256:'+record.PINS['results/study.json']], 'parent_artifact_ids': []},
            'limitations': p['limits']+[counter_note, 'FND checks structure and bytes,not scientific validity,authenticity or downstream admission.']}
        assert not errors(obj), errors(obj)
        path = OUT/('finite-scale-'+label+'.artifact.json')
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
                fake['units']['unit_domain_width'] = 'nm'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for key in ['period_tape', 'parent_results/study.json', 'legacy_study']:
        fake = copy.deepcopy(lineage)
        fake['bindings'][key]['sha256'] = '0'*64
        graph_checks.append(refused(key, 'source_graph', lambda: graph(fake)))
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
