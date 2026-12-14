"""Scientific corruptions and transitive surface-energy FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
from unittest.mock import patch

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/surface-energy-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from analyze_surface_energy import FREEZE, STUDY, AUDIT, UNITS


def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, KeyError, IndexError, TypeError) as e:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'Surface_energy_certificate_refused', 'message': str(e)}]}
    raise AssertionError('forgery admitted: '+label)


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    mutations = [
        ('false-status', lambda x: x.update(status='QUALIFIED')),
        ('false-version', lambda x: x.update(version='main')),
        ('physical-calibration-promotion', lambda x: x['limits'].update(physical_validation=True)),
        ('periodic-extension-promotion', lambda x: x['limits'].update(periodic_or_fixed_endpoint_extension=True)),
        ('wrong-sharp-limit-theorem', lambda x: x.update(sharp_limit_theorem='same for every boundary condition')),
        ('missing-old-view', lambda x: x['cohort']['views'].pop()),
        ('wrong-accepted-root', lambda x: x['cohort']['profiles'][0]['a'].__setitem__(0, '1/3')),
        ('missing-interface-integral', lambda x: x['profiles'].pop()),
        ('missing-retained-view', lambda x: x['views'].pop()),
        ('missing-finite-role', lambda x: x['finite_roles'].pop()),
        ('wrong-pi', lambda x: x.update(pi_interval=['3', '3'])),
        ('wrong-J-integral', lambda x: x['profiles'][0].update(J=['0', '0'])),
        ('forged-integrand-container', lambda x: x['profiles'][0]['integrand_binding'].update(gzip_sha256='0'*64)),
        ('wrong-truncated-integral', lambda x: x['profiles'][0]['truncated_J'].__setitem__('8', ['0', '0']))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(d)
        mutate(fake)
        checks.append(refused(label, lambda: audit.verify(fake, p)))
    r, source = d['profiles'][0], d['cohort']['profiles'][0]
    body = record.read(r['integrand_binding'])
    fields = []
    for label, mutate in [
        ('missing-quadrature-node', lambda x: x['nodes'].pop()),
        ('false-positive-node-zero', lambda x: x['nodes'].__setitem__(1, ['0', '0'])),
        ('false-binodal-node', lambda x: x['nodes'].__setitem__(0, ['1', '1'])),
        ('wrong-interaction-identity', lambda x: x.update(w='9'))]:
        fake = copy.deepcopy(body)
        mutate(fake)
        with patch.object(record, 'read', return_value=fake):
            fields.append(refused(label, lambda: audit.profile_check(r, source, p)))
    view = next(v for v in d['cohort']['views'] if v['H1_attainment'] == 'INFIMUM_NOT_ATTAINED')
    prof = next(v for v in d['profiles'] if v['w'] == view['w'])
    original = next(v for v in d['finite_roles'] if v['view_id'] == view['view_id'])
    scalar = []
    for label, mutate in [
        ('false-all-field-lower', lambda x: x.update(all_field_energy_excess_lower='1')),
        ('false-trial-upper', lambda x: x.update(regularized_trial_energy_excess_upper='0')),
        ('false-interface-width', lambda x: x.update(transition_width_upper='2')),
        ('false-inventory', lambda x: x.update(inventory_residual='1')),
        ('false-avoidance-bound', lambda x: x.update(avoid_one_well_energy_lower='1')),
        ('old-ceiling-comparison-forgery', lambda x: x.update(old_recovery_upper_strictly_improved=False))]:
        fake = copy.deepcopy(original)
        mutate(fake)
        scalar.append(refused(label, lambda: audit.finite_check(fake, view, prof, d['pi_interval'])))
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'integrand_refusals': len(fields),
        'finite_certificate_refusals': len(scalar), 'checks': checks, 'integrand_checks': fields, 'finite_checks': scalar,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'pinned_positive_complete_audit': True, 'scalar_refusals_are_not_repeated_complete_audits': True}
    path = OUT / 'surface-energy-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'report_refusals': len(checks), 'integrand_refusals': len(fields), 'finite_refusals': len(scalar)})


def graph(cat):
    d = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY
    assert cat['version'] == 'en02/surface-energy/integrand-catalogue/1.0.0' and cat['study_sha256'] == STUDY and cat['units'] == UNITS
    expected = [{'w': r['w'], **r['integrand_binding']} for r in d['profiles']]
    assert cat['integrands'] == expected and cat['accepted_parent_reports'] == record.PINS
    nodes = 0
    for r in expected:
        b = record.read(r)
        assert b['w'] == r['w']
        nodes += len(b['nodes'])
    for n, h in record.PINS.items():
        assert record.sha(OWNER / n) == h
    return {'integrand_bodies': len(expected), 'integrand_nodes': nodes, 'accepted_parent_reports': len(record.PINS),
        'canonical_and_container_hashes_reopened': True, 'old_proofs_globally_recomputed': False}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    path = OUT / 'surface-energy-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    catalogue = record.load(OUT / 'surface-energy-integrand-catalogue.json')
    reopened = graph(catalogue)
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != UNITS:
            found.append({'code': 'Surface_energy_dimensionless_units_refused', 'path': 'units'})
        return found
    prefix = 'successors/surface-energy-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'),
        ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
        ('analysis', 'docs/results/2026/11-21/surface-energy-analysis.json'),
        ('integrand-catalogue', 'docs/results/2026/11-21/surface-energy-integrand-catalogue.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:surface-energy:1.0.0:'+label, 'project_id': 'EN-02',
            'artifact_type': 'DimensionlessPhaseInterfaceEnergyCertificate', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'en02/surface-energy/'+label+'/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER / payload), 'units': dict(UNITS), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': [
                'Same authored dimensionless regular-solution model and accepted roots/minimum intervals. All147views/1470old labels retained;old proofs reused,not globally regenerated. Failed zero-gradient audit and correction preserved.',
                'One free-boundary H1interface on[0,1]. Sharp coefficient holds at each fixed interior coexistence mean as b decreases to0. No periodic/fixed-endpoint extension or uniform-in-mean limit at binodals.',
                'Finite-stiffness all-field lower and constructive upper are energy bounds. Tighter conservative ceilings do not compare minimizing fields or physical interfaces. No stationary optimizer or complete positive-b phase map.',
                'No material gradient calibration,physical interface width/energy,kinetics,nucleation barrier,hysteresis,voltage,Wh/kg,battery improvement or native consumer admission. No new empirical source or measurement.',
                'Primary reuses older directed Decimal/Machin routines. Separate integer-series/root arithmetic shares source intervals,IO and written derivation. Not a formal proof checker or independent physical validation.',
                'FND validates structure and bytes,not physical truth. No environment,installation,hardware,publication,operation or recovered-laptop merge;fresh source export/install remain storage-gated.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('surface-energy-'+label+'.artifact.json')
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
                fake['units']['surface_coefficient_over_sqrt_b'] = 'J/m2'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for kind in ['missing-integrand', 'wrong-canonical-hash', 'wrong-parent-identity']:
        fake = copy.deepcopy(catalogue)
        if kind == 'missing-integrand':
            fake['integrands'].pop()
        elif kind == 'wrong-canonical-hash':
            fake['integrands'][0]['canonical_sha256'] = '0'*64
        else:
            fake['accepted_parent_reports'][next(iter(record.PINS))] = '0'*64
        graph_checks.append(refused(kind, lambda: graph(fake)))
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks, 'structured_tamper_refusals': len(checks),
        'transitive_integrand_graph': reopened, 'transitive_refusals': len(graph_checks), 'graph_checks': graph_checks,
        'FND_source_changed': False, 'physical_validation': False, 'new_measurements': 0}
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'generic_refusals': len(checks), 'transitive_refusals': len(graph_checks)})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    globals()[a.mode](a.check)
