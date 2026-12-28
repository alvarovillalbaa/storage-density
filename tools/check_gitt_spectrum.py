"""Scientific report corruptions and versioned finite-spectrum FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/gitt-spectrum-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit
import record
from analyze_gitt_spectrum import pins, completion, analyze

def continuum_modules():
    child = STAGE/'continuum-v1.0.1'
    r = record.module('_gs_final_continuum_record', child/'record.py')
    with record.aliases({'record': r}):
        a = record.module('_gs_final_continuum_audit', child/'audit.py')
    return r, a

def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, KeyError, IndexError, TypeError, StopIteration) as e:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'GITT_finite_spectrum_certificate_refused', 'message': str(e)}]}
    raise AssertionError('forgery admitted:'+label)

def negative(check=False):
    scientific = pins()
    p = record.checked(scientific['freeze.json'])
    d = record.load(STAGE/'results/study.json')
    raw = record.tape(STAGE/'results/predictions.csv.gz')
    assert audit.verify(d, raw, p) == record.load(STAGE/'results/audit.json')
    checks = []
    mutations = [
        ('wrong-status', lambda x: x.update(status='QUALIFIED')),
        ('wrong-version', lambda x: x.update(version='main')),
        ('physical-validation-promotion', lambda x: x['limits'].update(physical_validation=True)),
        ('calibrated-error-promotion', lambda x: x['limits'].update(budgets_are_calibrated_sensor_uncertainty=True)),
        ('RC-identification-promotion', lambda x: x['limits'].update(R0_RC_diffusion_equilibrium_identified=True)),
        ('global-minimax-promotion', lambda x: x.update(global_minimax_optimum_claimed=True)),
        ('floating-replay-promotion', lambda x: x.update(floating_discovery_replayed=True)),
        ('missing-source-trace', lambda x: x['source_traces'].pop()),
        ('missing-rest-case', lambda x: x['cases'].pop()),
        ('physical-polarity-promotion', lambda x: x['cases'][0].update(orientation=-1)),
        ('rounded-clock-forgery', lambda x: x['cases'][0].update(normalized_times_sha256='0'*64)),
        ('missing-captured-proposal', lambda x: x['cases'][0]['rounds'][0]['proposal_binding'].update(sha256='0'*64)),
        ('zero-rate-as-finite-mode', lambda x: x['cases'][0]['rounds'][0]['primal']['finite_modes'][0].update(finite_x='0')),
        ('negative-mode-amplitude', lambda x: x['cases'][0]['rounds'][0]['primal']['finite_modes'][0].update(mass_V='-1')),
        ('wrong-source-anchor', lambda x: x['cases'][0]['rounds'][0]['primal'].update(anchor_last_oriented_V='0')),
        ('optimistic-error-bound', lambda x: x['cases'][0]['rounds'][0]['primal'].update(full_point_error_upper_V='0')),
        ('forged-prediction-hash', lambda x: x['cases'][0]['rounds'][0]['primal'].update(prediction_enclosure_sha256='0'*64)),
        ('false-zero-infimum', lambda x: x['cases'][0].update(parent_shape_lower_V='0'))]
    for label, mutate in mutations:
        print('checking '+label, flush=True)
        fake = copy.deepcopy(d)
        mutate(fake)
        checks.append(refused(label, lambda: audit.verify(fake, raw, p)))
    # Coherent header/body hashes do not excuse a forged first prediction.
    fake = copy.deepcopy(d)
    lines = raw.decode().splitlines()
    row = lines[1].split(',')
    row[-2:] = ['0', '0']
    lines[1] = ','.join(row)
    forged = ('\n'.join(lines)+'\n').encode()
    matching = []
    first = d['cases'][0]
    for line in lines[1:]:
        v = line.split(',')
        if tuple(map(int, v[:3])) == (first['run_id'], first['orientation'], 1):
            matching.append(list(map(int, v[4:])))
    fake['cases'][0]['rounds'][0]['primal']['prediction_enclosure_sha256'] = record.digest(matching)
    fake['predictions'].update(canonical_sha256=record.hashlib.sha256(forged).hexdigest(), gzip_sha256=record.hashlib.sha256(record.compress(forged)).hexdigest(), canonical_bytes=len(forged), gzip_bytes=len(record.compress(forged)))
    checks.append(refused('coherently-forged-first-prediction', lambda: audit.verify(fake, forged, p)))
    child_pins, child = completion()
    r, a = continuum_modules()
    cp = r.checked(child_pins['freeze.json'])
    assert a.verify(child, cp) == record.load(STAGE/'continuum-v1.0.1/results/audit.json')
    continuum_checks = []
    for label, mutate in [
        ('continuum-physical-promotion', lambda x: x['limits'].update(physical_validation=True)),
        ('missing-all-rate-case', lambda x: x['cases'].pop()),
        ('forged-zero-cover-bound', lambda x: x['cases'][0]['proofs'][0]['cover'].update(B_upper='0')),
        ('missing-infinite-rate-tail', lambda x: x['cases'][0]['proofs'][0]['cover']['breakpoints_x'].pop()),
        ('missing-zero-rate-endpoint', lambda x: x['cases'][0]['proofs'][0]['cover']['breakpoints_x'].pop(0)),
        ('forged-repaired-weights', lambda x: x['cases'][0]['proofs'][0].update(repaired_weights=[])),
        ('enlarged-all-rate-objective', lambda x: x['cases'][0]['proofs'][0].update(all_rate_error_lower_V='1')),
        ('false-open-classification', lambda x: x['cases'][0].update(status='UNRESOLVED_REALIZATION'))]:
        print('checking '+label, flush=True)
        fake = copy.deepcopy(child)
        mutate(fake)
        continuum_checks.append(refused(label, lambda: a.verify(fake, cp)))
    result = {'status': 'PASS', 'positive_complete_audit': True, 'complete_report_refusals': len(checks), 'checks': checks,
              'continuum_report_refusals': len(continuum_checks), 'continuum_checks': continuum_checks,
              'checker_sha256': record.sha(Path(__file__)), 'study_sha256': scientific['results/study.json'], 'audit_sha256': scientific['results/audit.json'],
              'continuum_pins': child_pins}
    path = OUT/'gitt-spectrum-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print(record.encoded({'status': 'PASS', 'complete_report_refusals': len(checks)}).decode(), end='')

def graph(cat):
    _, _, expected = analyze()
    assert cat == expected
    source = cat['source_table']
    assert record.sha(OWNER/source['path']) == source['sha256']
    for n, h in cat['parent_pins'].items():
        assert record.sha(record.PARENT/n) == h
    for n, h in cat['continuum_pins'].items():
        assert record.sha(STAGE/'continuum-v1.0.1'/n) == h
    prediction = cat['predictions']
    assert record.sha(STAGE/prediction['path']) == prediction['gzip_sha256']
    for binding in cat['proposals']:
        path = Path(binding['path'])
        assert not path.is_absolute() and '..' not in path.parts and not (STAGE/path).is_symlink()
        assert (STAGE/path).resolve().is_relative_to(STAGE/'results/proposals')
        assert record.sha(STAGE/path) == binding['sha256']
    return {'source_table_reopened': 1, 'accepted_parent_bindings_reopened': 3,
            'captured_proposals_reopened': len(cat['proposals']), 'complete_prediction_tapes_reopened': 1,
            'source_predictions_regenerated_by_graph': False}

def contracts(check=False):
    from research_contracts import validate, verify_payloads
    scientific = pins()
    child_pins, child = completion()
    p = record.load(STAGE/'protocol.json')
    path = OUT/'gitt-spectrum-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    cat = record.load(OUT/'gitt-spectrum-lineage.json')
    reopened = graph(cat)
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != p['units']:
            found.append({'code': 'GITT_spectrum_units_refused', 'path': 'units'})
        return found
    prefix = 'successors/gitt-spectrum-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'), ('study', prefix+'results/study.json'),
                ('audit', prefix+'results/audit.json'), ('predictions', prefix+'results/predictions.csv.gz'),
                ('analysis', 'docs/results/2026/11-21/gitt-spectrum-analysis.json'), ('lineage', 'docs/results/2026/11-21/gitt-spectrum-lineage.json'),
                ('continuum-freeze', prefix+'continuum-v1.0.1/freeze.json'), ('continuum-study', prefix+'continuum-v1.0.1/results/study.json'),
                ('continuum-audit', prefix+'continuum-v1.0.1/results/audit.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        producer = child_pins['freeze.json'] if label.startswith('continuum-') or label in ['analysis', 'lineage'] else scientific['freeze.json']
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:gitt-spectrum:1.0.1:'+label, 'project_id': 'EN-02',
               'artifact_type': 'ConditionalGITTSpectrumCertificate', 'producer_version': 'sha256:'+producer,
               'payload_schema': 'en02/gitt-spectrum/'+label+'/1.0.1', 'payload_path': payload,
               'payload_sha256': record.sha(OWNER/payload), 'units': p['units'], 'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+producer,
                              'source_refs': ['urn:sha256:'+scientific['freeze.json'], 'urn:sha256:'+child_pins['freeze.json']], 'parent_artifact_ids': []},
               'limitations': ['Conditional finite positive-rate existence or all-rate exclusion at original source samples,not global minimax optimality or physical validation.',
                               'All176320rows/159596rest samples/190runs and1520parent roles remain. Runs reuse five source traces,not independent specimens.',
                               '1mVis an authored budget,not calibrated uncertainty. Orientation is authored,not authenticated physical polarity. Passivity alone does not force same-sign modal amplitudes.',
                               'Per-run normalized masses/rates and offsets are mathematical witnesses,not physicalR0,RC,diffusion,equilibrium,chemistry ranking,shared material laws or pack parameters.',
                               'Captured floating proposals are reused for exact certificate replay,not floating-search reproducibility. New auditor excludes primary/tableau code and rechecks all old shape primal/duals;local quartet outcomes are pinned reused evidence.',
                               'No empirical holdout,new source body,measurement,installation,publication,hardware,native/consumer admission,operating authority or recovered-laptop merge. Source export/fresh install remain storage-gated. FND validates bytes/structure,not scientific truth.']}
        assert not errors(obj), errors(obj)
        target = OUT/('gitt-spectrum-'+label+'.artifact.json')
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
                fake['units']['uniform_error'] = 'kg'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for kind in ['forged-source-table', 'missing-proposal', 'forged-prediction-tape']:
        fake = copy.deepcopy(cat)
        if kind == 'forged-source-table':
            fake['source_table']['sha256'] = '0'*64
        elif kind == 'missing-proposal':
            fake['proposals'].pop()
        else:
            fake['predictions']['gzip_sha256'] = '0'*64
        graph_checks.append(refused(kind, lambda: graph(fake)))
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
              'structured_tamper_refusals': len(checks), 'transitive_source_graph': reopened,
              'transitive_refusals': len(graph_checks), 'graph_checks': graph_checks, 'FND_source_changed': False, 'physical_validation': False}
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'tamper_refusals': len(checks), 'graph_refusals': len(graph_checks)}).decode(), end='')

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
