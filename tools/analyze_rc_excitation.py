"""Read back accepted input-sensitivity profiles without fitting voltage labels."""

import argparse
import csv
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/rc-excitation-v1'
OUT = OWNER / 'docs/results/2026/11-18'
FREEZE = '47c57e7381d33a6e54b00dc7c08c7b1b7c858a24a7a28c7bd092f4af73275fed'
sys.path.insert(0, str(STAGE))
from common import checked, coefficients, encoded, load, sha


def table(rows):
    text = io.StringIO(newline=''); writer = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader(); writer.writerows(rows); return text.getvalue().encode()


def analyze():
    settings = checked(FREEZE); report = load(STAGE / 'results/study.json'); audit = load(STAGE / 'results/independent.json')
    assert report['status'] == audit['status'] == 'PASS' and report['frozen_coefficients'] == coefficients()
    assert report['freeze_sha256'] == audit['freeze_sha256'] == FREEZE and audit['study_sha256'] == sha(STAGE / 'results/study.json')
    assert len(report['scalar_rows']) == 112 and len(report['profiles']) == 8
    records = report['scalar_rows']; profiles = []; cells = []
    for cell in settings['cells']:
        known, free = [r for r in report['profiles'] if r['cell_id'] == cell]
        cells.append({'cell_id': cell, 'known_initial_profile_RMS_V_per_ohm': known['profile_RMS_V_per_ohm'],
                      'free_initial_profile_RMS_V_per_ohm': free['profile_RMS_V_per_ohm'],
                      'retained_profile_sensitivity': free['retained_profile_sensitivity_vs_known_initial'],
                      'known_initial_admitted_signed_witnesses': sum(w['admitted_parametric_nonseparation_witness'] for w in known['signed_witnesses']),
                      'free_initial_admitted_signed_witnesses': sum(w['admitted_parametric_nonseparation_witness'] for w in free['signed_witnesses'])})
    for row in report['profiles']:
        value = {key: row[key] for key in ('cell_id', 'initial_state_card', 'status', 'records', 'nonanchor_samples', 'profile_RMS_V_per_ohm', 'retained_profile_sensitivity_vs_known_initial')}
        for label, witness in zip(('minus', 'plus'), row['signed_witnesses'], strict=True):
            for key in ('delta_Rp_ohm', 'minimum_candidate_coefficient', 'passive_coefficient_card_admitted', 'model_voltage_difference_RMS_V', 'within_authored_RMS_difference_budget', 'admitted_parametric_nonseparation_witness'):
                value[label + '_' + key] = witness[key]
        profiles.append(value)
    csv_data = {'rc-excitation-records.csv': table(records), 'rc-excitation-profiles.csv': table(profiles)}
    witnesses = [w for row in report['profiles'] for w in row['signed_witnesses']]
    result = {'version': report['version'], 'status': 'PASS', 'counts': report['counts'], 'by_cell': cells,
              'pins': {name: sha(STAGE / name) for name in ('freeze.json', 'results/study.json', 'results/independent.json')},
              'CSV': {name: {'sha256': hashlib.sha256(raw).hexdigest(), 'rows': len(records) if name.endswith('records.csv') else len(profiles)} for name, raw in csv_data.items()},
              'scalar_retention_minimum': min(r['retained_scalar_sensitivity'] for r in records),
              'scalar_retention_maximum': max(r['retained_scalar_sensitivity'] for r in records),
              'nonnegative_coefficient_card_refusals': sum(not w['passive_coefficient_card_admitted'] for w in witnesses),
              'unconstrained_witnesses_within_authored_RMS_budget': sum(w['within_authored_RMS_difference_budget'] for w in witnesses),
              'independent_unresolved_witness_signs': audit['unresolved_witness_signs'],
              'interpretation': 'Fixed-model current-path sensitivity and signed parameter-card comparisons. No observed-voltage refit, measured confidence interval, constrained-optimum claim or physical parameter identification. Source history and initial stored energy remain unidentified.',
              'new_measurements': 0, 'new_untouched_holdout': False, 'physical_parameters_identified': False, 'operating_authority': 'none'}
    return result, records, profiles, csv_data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    result, records, profiles, data = analyze(); data['rc-excitation-analysis.json'] = encoded(result)
    for name, raw in data.items():
        path = OUT / name
        if args.check: assert path.read_bytes() == raw, path
        else:
            with path.open('xb') as stream: stream.write(raw)
    print({'status': 'PASS', 'records': len(records), 'profiles': len(profiles), 'pins': result['pins']})
