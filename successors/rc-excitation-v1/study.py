"""Frozen source-input sensitivity and complete signed counterfactual cards."""

import argparse
from datetime import datetime, timezone
import math

from common import HERE, OWNER, VERSION, cell_inputs, checked, coefficients, digest, encoded, load, model, sha, write
from kernel import profile_case, scalar_information


def seal():
    from common import check_files
    check_files(OWNER, load(HERE / 'source-binding.json')['files_sha256'])
    files = sorted(p for p in HERE.rglob('*') if p.is_file() and 'results' not in p.relative_to(HERE).parts and '__pycache__' not in p.parts and p.name != 'freeze.json')
    write(HERE / 'freeze.json', {'version': VERSION, 'recorded_at': datetime.now(timezone.utc).isoformat(),
                               'files_sha256': {str(p.relative_to(HERE)): sha(p) for p in files}})


def calculate(settings):
    beta = coefficients(); access = []; scalar_rows = []; profiles = []; fingerprints = []
    for cell in settings['cells']:
        records = cell_inputs(cell, settings, access); features = []; gains = []
        for record in records:
            X, charge = model.features(record['t'], record['i'], settings['tau_s'])
            g = [-math.expm1(-(t - record['t'][0]) / settings['tau_s']) for t in record['t']]
            features.append(X[1:]); gains.append(g[1:])
            row = {key: record[key] for key in ('cell_id', 'operation_index', 'discharge_index', 'voltage_time_sha256', 'current_time_sha256')}
            row['nonanchor_samples'] = len(X) - 1
            try: row.update(status='PASS', **scalar_information(X[1:], g[1:]))
            except Exception as error: row.update(status='FAIL', error_type=type(error).__name__, error=str(error))
            scalar_rows.append(row); fingerprints.append({'cell_id': cell, 'operation_index': record['operation_index'], 'current_time_sha256': record['current_time_sha256']})
        cell_profiles = []
        for card in settings['initial_state_cards']:
            row = {'cell_id': cell, 'initial_state_card': card, 'records': len(records), 'nonanchor_samples': sum(len(x) for x in features)}
            try: row.update(status='PASS', **profile_case(features, gains, card, beta, settings))
            except Exception as error: row.update(status='FAIL', error_type=type(error).__name__, error=str(error))
            profiles.append(row); cell_profiles.append(row)
        if all(row['status'] == 'PASS' for row in cell_profiles):
            known, free = cell_profiles
            known['retained_profile_sensitivity_vs_known_initial'] = 1.
            free['retained_profile_sensitivity_vs_known_initial'] = free['profile_RMS_V_per_ohm'] / known['profile_RMS_V_per_ohm']
            if free['profile_RMS_V_per_ohm'] > known['profile_RMS_V_per_ohm'] + 1e-8: free.update(status='FAIL', error='nuisance sensitivity monotonicity failed')
        print({'cell': cell, 'scalar_rows_retained': len(scalar_rows), 'profiles_retained': len(profiles)}, flush=True)
    groups = {}
    for row in fingerprints: groups.setdefault(row['current_time_sha256'], []).append(row)
    complete = len(scalar_rows) == settings['scalar_record_cases'] and len(profiles) == settings['profile_cases'] and all(r['status'] == 'PASS' for r in scalar_rows + profiles)
    witnesses = [w for r in profiles if r['status'] == 'PASS' for w in r['signed_witnesses']]
    return {'version': VERSION, 'status': 'PASS' if complete and len(witnesses) == settings['signed_witnesses'] else 'FAIL',
            'source_access': access, 'frozen_coefficients': beta,
            'counts': {'scalar_record_cases': len(scalar_rows), 'profile_cases': len(profiles), 'signed_witnesses': len(witnesses),
                       'input_samples': sum(r['nonanchor_samples'] + 1 for r in scalar_rows),
                       'nonanchor_samples': sum(r['nonanchor_samples'] for r in scalar_rows), 'distinct_current_time_histories': len(groups),
                       'admitted_parametric_nonseparation_witnesses': sum(w['admitted_parametric_nonseparation_witness'] for w in witnesses)},
            'scalar_rows': scalar_rows, 'profiles': profiles, 'repeated_current_time_histories': [v for v in groups.values() if len(v) > 1],
            'observed_voltage_labels_used_for_projection': False, 'parent_coefficients_refitted': False,
            'new_measurements': 0, 'new_untouched_holdout': False, 'physical_parameters_identified': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('seal', 'capture', 'audit', 'replay', 'audit-replay'))
    parser.add_argument('--freeze-sha256'); parser.add_argument('--study-sha256'); parser.add_argument('--audit-sha256'); args = parser.parse_args()
    if args.mode == 'seal': seal(); print(sha(HERE / 'freeze.json')); return
    settings = checked(args.freeze_sha256)
    if args.mode in ('capture', 'replay'):
        if args.mode == 'capture': write(HERE / 'results/capture-attempt.json', {'version': VERSION, 'freeze_sha256': args.freeze_sha256, 'started_at': datetime.now(timezone.utc).isoformat()})
        elif sha(HERE / 'results/study.json') != args.study_sha256: raise ValueError('external study mismatch')
        result = calculate(settings); result['freeze_sha256'] = args.freeze_sha256; target = HERE / 'results/study.json'
    else:
        if sha(HERE / 'results/study.json') != args.study_sha256: raise ValueError('external study mismatch')
        if args.mode == 'audit-replay' and sha(HERE / 'results/independent.json') != args.audit_sha256: raise ValueError('external audit mismatch')
        from audit import audit
        result = audit(settings, load(HERE / 'results/study.json')); result.update(freeze_sha256=args.freeze_sha256, study_sha256=args.study_sha256)
        target = HERE / 'results/independent.json'
    if args.mode.endswith('replay'):
        if target.read_bytes() != encoded(result): raise ValueError('exact replay mismatch')
    else: write(target, result)
    print({'mode': args.mode, 'status': result['status'], 'sha256': sha(target)})
    if result['status'] != 'PASS': raise SystemExit(1)


if __name__ == '__main__': main()
