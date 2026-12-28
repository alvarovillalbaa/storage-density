"""Refusals for both versions and dimensionless derived FND artifacts."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/global-energy-v1'
REFINEMENT = STAGE / 'analytic-refinement-v1.0.1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(REFINEMENT)); sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import record
import audit
import refine_audit
from analyze_global_energy import FREEZE, STUDY, REFINE_FREEZE, REFINE_STUDY


def negative(check=False):
    base = record.load(STAGE / 'results/study.json'); refined = record.load(REFINEMENT / 'results/study.json')
    mutations = [
        ('block-missing-row', 'base', lambda d: d['rows'].pop()),
        ('block-false-node-cost', 'base', lambda d: d['rows'][0]['node_lower_integers'].__setitem__(0, 1000000000000000)),
        ('block-false-state-digest', 'base', lambda d: d['rows'][0]['levels'][0].update(table_sha256='0'*64)),
        ('block-erased-source-refusal', 'base', lambda d: d['source_family_refusals'].pop()),
        ('moment-missing-certificate', 'refined', lambda d: d['certificates'].pop()),
        ('moment-false-root', 'refined', lambda d: d['certificates'][0].update(variance_bracket=['0','1/4'])),
        ('moment-false-lower-support', 'refined', lambda d: d['certificates'][0]['polynomial_minimum_enclosure'].__setitem__(0, '0')),
        ('profile-false-upper-energy', 'refined', lambda d: d['profiles'][0].update(best_admissible_upper_energy='0')),
        ('exact-global-promotion', 'refined', lambda d: d['limits'].update(global_stationary_profile_minimality_proven=True)),
        ('physical-promotion', 'refined', lambda d: d['limits'].update(physical_validation=True)),
        ('zero-suboptimality-promotion', 'refined', lambda d: d['profiles'][0].update(profile_suboptimality_gap_upper='0')),
        ('missing-profile', 'refined', lambda d: d['profiles'].pop())]
    checks = []
    for name, kind, mutate in mutations:
        fake = copy.deepcopy(base if kind == 'base' else refined); mutate(fake)
        try:
            audit.verify(fake, FREEZE, STUDY) if kind == 'base' else refine_audit.verify(fake, REFINE_FREEZE, REFINE_STUDY)
        except (ValueError, KeyError, TypeError, IndexError, ZeroDivisionError) as exc:
            checks.append({'case': name, 'version': kind, 'rejected': True, 'structured_errors': [{'code': 'global_energy_refused', 'message': str(exc)}]})
        else:
            raise AssertionError('complete-report forgery admitted: '+name)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'refinement_study_sha256': REFINE_STUDY}
    target = OUT / 'global-energy-negative-reports.json'
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE); receipt = OUT / 'global-energy-fnd.json'
    created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/global-energy-v1/'; rp = prefix+'analytic-refinement-v1.0.1/'
    payloads = [('block-freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'), ('block-study', prefix+'results/study.json'),
        ('block-audit', prefix+'results/audit.json'), ('refinement-freeze', rp+'freeze.json'), ('refinement-study', rp+'results/study.json'),
        ('refinement-audit', rp+'results/audit.json'), ('analysis', 'docs/results/2026/11-19/global-energy-analysis.json')]
    units = {k: '1' for k in ['relative_free_energy', 'composition', 'variance', 'gradient_parameter', 'interaction', 'suboptimality_gap']}
    def errors(obj):
        out = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            out += [{'code': 'dimensionless_variational_units', 'path': 'units'}]
        return out
    artifacts, checks = [], []
    for label, path in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:global-energy:1.0.1:'+label, 'project_id': 'EN-02',
            'artifact_type': 'ConditionalGlobalVariationalEnergyBound', 'producer_version': 'sha256:'+REFINE_FREEZE,
            'payload_schema': 'en02/global-energy/'+label+'/1.0.1', 'payload_path': path, 'payload_sha256': record.sha(OWNER / path),
            'units': dict(units), 'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+REFINE_FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE, 'urn:sha256:'+REFINE_FREEZE], 'parent_artifact_ids': []},
            'limitations': ['Same authored half-mean closed regular-solution functional and19exposed stationary fundamentals,with23source-family refusals retained. No physical parameter,new sample,dataset or measurement.',
                'V1all-field block/mass/bin lower relaxation remains valid and immutable;the separately frozen1.0.1analytic refinement follows inspection of broad v1bounds. No independent confirmation or novelty-priority claim.',
                'Parent b/energy enclosures remain accepted inputs,including six numerical energy-sign indeterminacies. Stronger lower bounds do not reclassify their original signs.',
                'Poincare/semiconvex/tent/Jensen arguments and exact integer/rational audits qualify this stated model only. The independent routes share written mathematics and parent enclosures;no formal proof checker.',
                'Polynomial minimizing variance and relaxed bin paths need not correspond to any continuous minimizing field. Polynomial upper values are not admissible physical energy upper bounds.',
                'All19exact global-minimum statuses remain NOT_DETERMINED. No full phase map,dynamical stability,material gradient length,time,temperature,mobility,voltage,pack/aircraft coupling,physical validation or operating authority.']}
        assert not errors(obj), errors(obj); target = OUT / ('global-energy-'+label+'.artifact.json')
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
                fake['units']['relative_free_energy'] = 'Wh'
            found = errors(fake); assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'parent_profiles_reused_in_place': 19, 'new_dataset_issued': False, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert receipt.read_bytes() == record.encoded(result)
    else:
        record.write(receipt, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['negative', 'contracts']); p.add_argument('--check', action='store_true'); a = p.parse_args(); globals()[a.mode](a.check)
