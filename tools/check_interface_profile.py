"""Whole-report refusals and source-bound dimensionless FND evidence."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/interface-profile-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit
import record
from analyze_interface_profile import PINS


def negative(check=False):
    original = record.load(STAGE/'results/study.json')
    expected = audit.reconstruct(PINS['freeze.json'], original)
    intervals = audit.compare(original, expected)
    saved = record.load(STAGE/'results/audit.json')
    assert saved['status'] == 'PASS' and saved['independently_contained_intervals'] == intervals
    changes = [
        ('missing-potential', lambda d: d['profiles'].pop()),
        ('duplicate-potential', lambda d: d['profiles'].__setitem__(1, copy.deepcopy(d['profiles'][0]))),
        ('false-binodal', lambda d: d['profiles'][0].update(a=['1/4', '1/4'])),
        ('false-energy', lambda d: d['profiles'][0].update(energy_over_epsilon=['0', '0'])),
        ('false-curvature', lambda d: d['profiles'][0].update(well_curvature=['0', '0'])),
        ('false-tail', lambda d: d['profiles'][0].update(tail_length_over_epsilon=['0', '0'])),
        ('false-center-gradient', lambda d: d['profiles'][0].update(maximum_gradient_times_epsilon=['0', '0'])),
        ('finite-pure-phase-width', lambda d: d['profiles'][0].update(full_pure_phase_width='1')),
        ('missing-width', lambda d: d['widths'].pop()),
        ('zero-width-promotion', lambda d: d['widths'][0].update(width_over_epsilon=['0', '0'])),
        ('wrong-pi-scaling', lambda d: d['widths'][0].update(width_over_sqrt_b=['0', '0'])),
        ('wrong-energy-width-product', lambda d: d['widths'][0].update(energy_width_product_over_epsilon_squared=['0', '0'])),
        ('missing-point', lambda d: d['points'].pop()),
        ('false-left-coordinate', lambda d: d['points'][0].update(position_over_epsilon=['0', '0'])),
        ('false-center-composition', lambda d: d['points'][3].update(composition=['0', '0'])),
        ('missing-old-view', lambda d: d['source_views'].pop()),
        ('finite-optimizer-transfer', lambda d: d.update(finite_domain_optimizer_identified=True)),
        ('old-state-reclassification', lambda d: d.update(old_state_labels_reclassified=True)),
        ('physical-width-promotion', lambda d: d.update(physical_interface_width_identified=True)),
        ('physical-validation-promotion', lambda d: d.update(physical_validation=True)),
        ('native-promotion', lambda d: d.update(native_admission=True)),
        ('extra-operating-claim', lambda d: d.update(hardware_ready=True))]
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        try:
            audit.compare(fake, expected)
        except ValueError as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [{'code': 'interface_profile_complete_record_refusal', 'message': str(exc)}]})
        else:
            raise AssertionError('accepted corrupt report:'+name)
    result = {'status': 'PASS', 'positive_complete_reconstruction_recomputed': True,
        'secondary_result_reused_for_corruption_checks': True, 'whole_record_refusals': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': PINS['results/study.json']}
    target = OUT/'interface-profile-negative.json'
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print(record.encoded({'status': 'PASS', 'whole_record_refusals': len(checks)}).decode(), end='')


def graph(cat):
    study = record.load(STAGE/'results/study.json')
    expected = [{'profile_id': r['profile_id'], 'binding': r['source_integrand_binding']} for r in study['profiles']]
    if cat != {'version': 'en02/interface-profile/source-catalogue/1.0.0', 'parent_pins': record.PINS,
        'profile_bindings': expected, 'old_bodies_copied': False}:
        raise ValueError('complete source catalogue mismatch')
    nodes = 0
    for profile in study['profiles']:
        body = record.body({'w': profile['w'], 'integrand_binding': profile['source_integrand_binding']})
        nodes += len(body['nodes'])
    record.source_metadata()
    return {'source_bodies': len(expected), 'nodes': nodes, 'canonical_and_container_hashes_reopened': True,
        'old_bodies_copied': False, 'old_finite_domain_proofs_globally_regenerated': False}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(PINS['freeze.json'])
    target = OUT/'interface-profile-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    catalogue = record.load(OUT/'interface-profile-source-catalogue.json')
    reopened = graph(catalogue)
    parent = record.load(OWNER/'docs/results/2026/11-21/surface-energy-study.artifact.json')['artifact_id']
    units = {'composition': '1', 'interaction_w': '1', 'width_over_epsilon': '1', 'tail_length_over_epsilon': '1',
        'maximum_gradient_times_epsilon': '1', 'energy_over_epsilon': 'dimensionless model energy per source coordinate'}
    artifacts, checks = [], []

    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'interface_profile_dimensionless_units', 'path': 'units'})
        return found

    prefix = 'successors/interface-profile-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'),
        ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
        ('analysis', 'docs/results/2026/11-22/interface-profile-analysis.json'),
        ('widths', 'docs/results/2026/11-22/interface-profile-widths.csv'),
        ('points', 'docs/results/2026/11-22/interface-profile-points.csv'),
        ('source-catalogue', 'docs/results/2026/11-22/interface-profile-source-catalogue.json')]
    for name, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:interface-profile:1.0.0:'+name, 'project_id': 'EN-02',
            'artifact_type': 'DimensionlessInfiniteLineInterfaceEvidence', 'producer_version': 'sha256:'+PINS['freeze.json'],
            'payload_schema': 'en02/interface-profile/'+name+'/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER/payload), 'units': units, 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+PINS['freeze.json'],
                'source_refs': [prefix+'reference.md', prefix+'protocol.json'], 'parent_artifact_ids': [parent]},
            'limitations': ['Same four authored dimensionless regular-solution potentials and retained binodal/integrand evidence;not new physical chemistry data or independent confirmation.',
                'Relative-energy minimizing wall on the entire real line,modulo translation/reflection. No finite inventory is imposed;no finite Neumann optimizer or full phase map is identified.',
                'Three explicit composition-gap quantiles give12widths and28implicit level positions. Pure-phase width is infinite;quantiles are not10-90percent.',
                'All147old views/1470labels and180finite-b energy roles remain. Same-potential joins do not transfer an infinite wall into finite-mean minimizers.',
                'No physical gradient coefficient,nm,material interface energy,kinetics,voltage,Wh/kg,battery gain,native admission or operating authority.',
                'Independent log/root arithmetic shares source intervals,Fraction,written wall theory and convex quadrature. No formal proof checker or physical validation.']}
        assert not errors(obj), errors(obj)
        path = OUT/('interface-profile-'+name+'.artifact.json')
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
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for kind in ['missing-profile', 'wrong-source-container', 'wrong-parent-pin']:
        fake = copy.deepcopy(catalogue)
        if kind == 'missing-profile':
            fake['profile_bindings'].pop()
        elif kind == 'wrong-source-container':
            fake['profile_bindings'][0]['binding']['gzip_sha256'] = '0'*64
        else:
            fake['parent_pins']['freeze.json'] = '0'*64
        try:
            graph(fake)
        except ValueError as exc:
            graph_checks.append({'case': kind, 'rejected': True, 'structured_errors': [{'code': 'interface_source_graph_refusal', 'message': str(exc)}]})
        else:
            raise AssertionError('accepted bad catalogue:'+kind)
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
        'structured_tamper_refusals': len(checks), 'source_graph': reopened, 'graph_checks': graph_checks,
        'FND_source_changed': False, 'physical_validation': False, 'native_admission': False}
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'tamper_refusals': len(checks), 'graph_refusals': len(graph_checks)}).decode(), end='')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
