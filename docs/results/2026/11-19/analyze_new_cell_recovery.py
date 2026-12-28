"""Exact tabulation of the unchanged registered four-cell transfer outcome."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent; OWNER = Path(__file__).resolve().parents[4]; STAGE = OWNER/'successors/new-cell-transfer-v1'; BOUNDARY = OWNER/'successors/new-cell-transfer-v1.0.2'
sys.path.insert(0, str(BOUNDARY)); import run as boundary
science = boundary.science
REGISTRATION = '369b7c0933f9fee45389f8b038b0f0c49a4151dd8c8ac2debf8bdafbed9e5409'
FREEZE = '5b37ef2d0e4cfb7a576c00c518741e06f97423ed0b4f76d75a9d0ba2e693d564'
SOURCE = '28bc4e44fb4cad53efe285f4ab071eb742e339282b8778c9a6d8d965c29e8819'
STUDY = 'a7002dcdd0efd5996c4bccdf43bafa736a2f16a09293f5cfc935fc967ad91a2e'
AUDIT = 'f0393b4bdb6fcd8a23c19b92448b5549bf02d100689a8df421b8a307531b7051'


def shown(value, upper=False):
    q = Q(value)*1000; n = -((-q.numerator)//q.denominator) if upper else q.numerator//q.denominator
    whole, part = divmod(abs(n), 1000)
    return ('-' if n < 0 else '')+str(whole)+'.'+str(part).zfill(3)


def display(value): return '['+shown(value)+', '+shown(value, True)+']'


def csv_bytes(rows):
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n'); writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    boundary.checked(FREEZE)
    for path, pin in [(STAGE/'source-admission.json', SOURCE), (STAGE/'results/study.json', STUDY), (STAGE/'results/independent.json', AUDIT)]: assert science.sha(path) == pin
    report = science.load(STAGE/'results/study.json'); audit = science.load(STAGE/'results/independent.json'); context = science.load(BOUNDARY/'source-context.json')
    assert report['status'] == audit['status'] == 'PASS' and report['relative_transfer_target'] == 'NOT_MET'
    cells = []; summaries = []; records = []; presentations = []
    for case in report['cases']:
        source = case['source']; cell = case['cell_id']
        assert not source['invalid_records'] and source['discharges'] == len(source['records']) == 72
        cells.append({'cell_id': cell, 'discharges': source['discharges'], 'samples': source['recorded_samples'], 'operations': source['operations'],
            'source_ambient_C': source['ambient_temperatures_C'][0], 'MAT_member_sha256': source['MAT_member_sha256'],
            'relative_RC_RMSE_reduction': case['relative_RC_RMSE_reduction'], 'relative_target_pass': Q(case['relative_RC_RMSE_reduction']) >= Q('0.10'),
            'relative_transfer_target': report['relative_transfer_target']})
        presentations.append({'cell_id': cell, 'monotone_RC_mV': display(1000*Q(case['scores']['monotone_rc']['macro_RMSE_V'])),
            'quadratic_RC_mV': display(1000*Q(case['scores']['quadratic_rc']['macro_RMSE_V'])),
            'relative_RMSE_reduction_percent': display(100*Q(case['relative_RC_RMSE_reduction']))})
        for arm, scores in case['scores'].items():
            summaries.append({'cell_id': cell, 'arm': arm, **{k: v for k, v in scores.items() if k not in ('rows', 'scored_charge_domain_extrapolation_samples')},
                'charge_extrapolation_samples': scores.get('scored_charge_domain_extrapolation_samples', 'NOT_DEFINED_FOR_QUADRATIC'), **case['absolute_diagnostics'][arm]})
            for row in scores['rows']:
                base = {k: v for k, v in row.items() if k not in ('minimum_incremental_charge_Ah', 'maximum_incremental_charge_Ah', 'scored_charge_domain_extrapolation_samples')}
                base.update(arm=arm, minimum_incremental_charge_Ah=row.get('minimum_incremental_charge_Ah', 'NOT_DEFINED_FOR_QUADRATIC'),
                    maximum_incremental_charge_Ah=row.get('maximum_incremental_charge_Ah', 'NOT_DEFINED_FOR_QUADRATIC'),
                    scored_charge_domain_extrapolation_samples=row.get('scored_charge_domain_extrapolation_samples', 'NOT_DEFINED_FOR_QUADRATIC'))
                records.append(base)
    counts = {'source_cells': len(cells), 'discharges': sum(c['discharges'] for c in cells), 'recorded_samples': sum(c['samples'] for c in cells),
        'record_arms': len(records), 'scored_sample_arms': sum(r['scored_samples'] for r in records),
        'relative_target_cells_passed': sum(c['relative_target_pass'] for c in cells),
        'absolute_diagnostic_tests': len(summaries)*3, 'absolute_diagnostic_failures': sum(not r[k] for r in summaries for k in ('macro_RMSE_pass', 'maximum_voltage_error_pass', 'maximum_energy_error_pass')),
        'cross_history_duplicate_groups': len(report['cross_history_duplicate_groups'])}
    assert counts == {'source_cells': 4, 'discharges': 288, 'recorded_samples': 98076, 'record_arms': 1152, 'scored_sample_arms': 391152,
                      'relative_target_cells_passed': 0, 'absolute_diagnostic_tests': 48, 'absolute_diagnostic_failures': 48, 'cross_history_duplicate_groups': 0}
    tables = {'new-cell-recovery-cells.csv': cells, 'new-cell-recovery-scores.csv': summaries, 'new-cell-recovery-records.csv': records}
    payloads = {name: csv_bytes(rows) for name, rows in tables.items()}
    result = {'status': 'PASS', 'version': boundary.VERSION, 'analyzer_sha256': science.sha(Path(__file__)), 'pins': {'registration': REGISTRATION, 'boundary_freeze': FREEZE, 'source_admission': SOURCE, 'study': STUDY, 'audit': AUDIT},
        'counts': counts, 'relative_transfer_target': report['relative_transfer_target'], 'display': presentations, 'independent_audit': audit,
        'context': context['context'], 'CSV': {name: {'rows': len(tables[name]), 'sha256': hashlib.sha256(raw).hexdigest()} for name, raw in payloads.items()},
        'new_primary_measurements': 0, 'new_fit_or_selection': False, 'globally_untouched_holdout': False, 'physical_parameter_identification': False,
        'physical_pack_thermal_lifetime_validation': False, 'matched_condition_replication': False, 'operating_authority': 'none'}
    return result, tables, payloads


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); a = parser.parse_args(); result, tables, payloads = analyze()
    if a.check:
        assert (OUT/'new-cell-recovery-analysis.json').read_bytes() == science.encoded(result)
        for name, raw in payloads.items(): assert (OUT/name).read_bytes() == raw
    else:
        science.exclusive(OUT/'new-cell-recovery-analysis.json', result)
        for name, raw in payloads.items():
            with (OUT/name).open('xb') as stream: stream.write(raw)
    print({'status': 'PASS', 'counts': result['counts'], 'display': result['display']})
