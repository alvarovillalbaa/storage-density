"""Full-report refusals and portable derived workbook/source artifacts."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/lfp-workbook-v1'
OUT = OWNER / 'docs/results/2026/11-20'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from analyze_lfp_workbook import FREEZE, STUDY, AUDIT


def negative(check=False):
    record.checked(FREEZE)
    d = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY and audit.verify(d)['status'] == 'PASS'
    mutations = [
        ('missing-column', lambda x: x['columns'].pop()),
        ('cohort-denominator', lambda x: x['counts'].update(numeric_cells=1)),
        ('workbook-source-forgery', lambda x: x.update(workbook_sha256='0' * 64)),
        ('Header-count-forgery', lambda x: x.update(Header_cells=0)),
        ('Header-identity-forgery', lambda x: x.update(Header_canonical_sha256='0' * 64)),
        ('merge-provenance-erased', lambda x: x.update(Header_merges=0)),
        ('old-trace-forgery', lambda x: x['traces'][0].update(canonical_time_voltage_sha256='0' * 64)),
        ('rounding-difference-erased', lambda x: x['columns'][0].update(max_absolute_difference='0')),
        ('round15-match-denominator', lambda x: x['columns'][0].update(round15_equal_cells=0)),
        ('physical-error-bound-promotion', lambda x: x['limits'].update(per_point_uncertainty_calibrated=True)),
        ('selected-range-invented', lambda x: x['limits'].update(selected_measurement_range_known=True)),
        ('export-algorithm-authenticated', lambda x: x['limits'].update(author_export_algorithm_authenticated=True)),
        ('unselected-source-sheet-erased', lambda x: x['unselected_data_sheets'].pop()),
        ('carried-cell-tape-identity', lambda x: x['cell_tape'].update(gzip_sha256='0' * 64))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(d)
        mutate(fake)
        try:
            audit.verify(fake)
        except (AssertionError, ValueError, KeyError, IndexError, TypeError) as e:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'Workbook_source_reconciliation_refused', 'message': str(e)}]})
        else:
            raise AssertionError('forgery admitted: ' + label)
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'positive_complete_independent_audit': True,
        'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT}
    target = OUT / 'lfp-workbook-negative.json'
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'complete_report_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    target = OUT / 'lfp-workbook-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    units = {'source_time': 'h', 'source_voltage': 'V', 'rounding_significant_digits': '1'}
    def errors(obj):
        result = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            result.append({'code': 'Workbook_source_units_refused', 'path': 'units'})
        return result
    prefix = 'successors/lfp-workbook-v1/'
    payloads = [('workbook', prefix + 'source/ocv_relaxation_24h.xlsx'), ('Header', prefix + 'header-transcription.json'),
        ('study', prefix + 'results/study.json'), ('cell-tape', prefix + 'results/cell-comparisons.json.gz'),
        ('audit', prefix + 'results/audit.json'), ('analysis', 'docs/results/2026/11-20/lfp-workbook-analysis.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'EN-02:lfp-workbook:1.0.0:' + label, 'project_id': 'EN-02',
            'artifact_type': 'PinnedWorkbookRepresentationReconciliation', 'producer_version': 'sha256:' + FREEZE,
            'payload_schema': 'en02/lfp-workbook/' + label + '/1.0.0', 'payload_path': payload, 'payload_sha256': record.sha(OWNER / payload),
            'units': dict(units), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': ['urn:sha256:' + FREEZE, 'https://doi.org/10.21227/651q-8v82'], 'parent_artifact_ids': []},
            'limitations': ['Source-byte identity and this wrapper are derived provenance checks;the underlying publisher reports measurements. No new primary measurements,physical authenticity or DOI-host verification is established.',
                'Header methods,equipment and merged metadata are source reports,not per-point calibration,known selected range,physical serial,lot,equilibrium or RCparameters.',
                'Exact rational comparison and a declared15significant-digit rounding map do not authenticate the authors export algorithm or physical error bounds. All old CSVvalues/clocks and18canonical trace hashes remain unchanged.',
                'Related-paper row correspondence,filtering/history and independent human source review remain unresolved. Twelve other chemistry sheets are not numerically analyzed or admitted as holdout.',
                'No native parameter admission,chemistry ranking,pack prediction,hardware,operation,publication,installation or recovered-laptop merge. FND checks bytes/structure,not physical validity.']}
        assert not errors(obj), errors(obj)
        path = OUT / ('lfp-workbook-' + label + '.artifact.json')
        if check:
            assert path.read_bytes() == record.encoded(obj)
        else:
            record.write(path, obj)
        artifacts.append({'path': path.name, 'sha256': record.sha(path)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['source_voltage'] = 'mV'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'FND_source_changed': False, 'physical_validation': False, 'new_measurements': 0}
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['negative', 'contracts'])
    p.add_argument('--check', action='store_true')
    a = p.parse_args()
    globals()[a.mode](a.check)
