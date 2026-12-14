"""Frozen complete-rest matrix;floating proposals are captured before certification."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
import time
import record
import kernel

def execute(p, captured=None):
    began = time.monotonic()
    parent = record.parent()
    traces, runs = record.source()
    assert traces == parent['source_traces'] and len(runs) == p['expected_rest_runs']
    tape = ['run,orientation,round,source_index,lower_dyadic40,upper_dyadic40']
    old_cases = {} if captured is None else {(c['run_id'], c['orientation']): c for c in captured['cases']}
    cases = []
    proposal_count = points = modes = 0
    for run in runs:
        for orientation in p['orientations']:
            card = next(c for c in parent['shape_certificates'] if (c['run_id'], c['orientation']) == (run['run_id'], orientation))
            lower = F(card['minimum_uniform_error_V'])
            if lower > F(p['target_budget_V']):
                continue
            def capture(round_number, generate):
                name = f"results/proposals/run-{run['run_id']:03d}-s{orientation:+d}-round-{round_number}.json"
                path = record.HERE/name
                if captured is None:
                    record.write(path, generate())
                    binding = {'path': name, 'sha256': record.sha(path)}
                else:
                    old = old_cases[(run['run_id'], orientation)]['rounds'][round_number-1]
                    binding = old['proposal_binding']
                    assert binding['path'] == name and record.sha(path) == binding['sha256']
                return record.load(path), binding
            case = kernel.run_case(run, orientation, p, capture, lower)
            for step in case['rounds']:
                primal = step['primal']
                predictions = primal.pop('prediction_enclosures')
                for i, (lo, hi) in enumerate(predictions):
                    tape.append(f"{run['run_id']},{orientation},{step['round']},{run['first_source_index']+i},{lo},{hi}")
                proposal_count += 1
                points += primal['source_points_checked']
                modes += len(primal['finite_modes'])
            cases.append(case)
            print(json.dumps({'run': run['run_id'], 'orientation': orientation, 'status': case['status'], 'rounds': len(case['rounds'])}), flush=True)
            assert time.monotonic()-began < p['phase_wall_seconds']
    by_id = {(c['run_id'], c['orientation']): c for c in cases}
    screens = []
    for old in parent['screens']:
        case = by_id.get((old['run_id'], old['orientation']))
        upper = None if case is None else case['uniform_error_upper_V']
        status = old['status'] if old['shape_refuted'] else 'FINITE_POSITIVE_SPECTRUM_WITNESS' if upper is not None and F(upper) <= F(old['allowance_V']) else 'UNRESOLVED_REALIZATION'
        screens.append({'shape_id': old['shape_id'], 'run_id': old['run_id'], 'orientation': old['orientation'],
                        'allowance_V': old['allowance_V'], 'parent_status': old['status'],
                        'finite_spectrum_error_upper_V': upper, 'status': status,
                        'newly_resolved_parent_open': old['status'] == 'SHAPE_COMPATIBLE_SPECTRUM_UNRESOLVED' and status == 'FINITE_POSITIVE_SPECTRUM_WITNESS'})
    raw = ('\n'.join(tape)+'\n').encode()
    compressed = record.compress(raw)
    counts = {'source_rows': p['expected_source_rows'], 'rest_runs': len(runs), 'rest_samples': sum(t['rest_samples'] for t in traces),
              'parent_shape_roles': len(parent['shape_certificates']), 'parent_screen_roles': len(screens),
              'searched_run_orientation_roles': len(cases), 'captured_proposals': proposal_count,
              'full_source_prediction_checks': points, 'finite_mode_roles': modes,
              'case_statuses': dict(sorted(Counter(c['status'] for c in cases).items())),
              'screen_statuses': dict(sorted(Counter(s['status'] for s in screens).items())),
              'newly_resolved_parent_open_screens': sum(s['newly_resolved_parent_open'] for s in screens)}
    assert counts['rest_samples'] == p['expected_rest_samples'] and counts['parent_shape_roles'] == 380 and counts['parent_screen_roles'] == 1520
    return {'status': 'PASS', 'version': record.VERSION, 'parent_pins': record.PINS,
            'source_traces': traces, 'cases': cases, 'screens': screens, 'counts': counts,
            'predictions': {'path': 'results/predictions.csv.gz', 'canonical_sha256': record.hashlib.sha256(raw).hexdigest(),
                            'gzip_sha256': record.hashlib.sha256(compressed).hexdigest(), 'canonical_bytes': len(raw), 'gzip_bytes': len(compressed)},
            'floating_discovery_replayed': False, 'old_local_quartets_reused_not_recomputed': True,
            'global_minimax_optimum_claimed': False, 'limits': p['limits'], 'units': p['units']}, raw

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
        result, raw = execute(p)
        with (record.HERE/'results/predictions.csv.gz').open('xb') as f:
            f.write(record.compress(raw))
        record.write(path, result)
    else:
        assert record.sha(path) == args.study_sha256
        result, raw = execute(p, record.load(path))
        assert record.load(path) == record.pack(result) and record.tape(record.HERE/'results/predictions.csv.gz') == raw
    print(record.encoded({'status': 'PASS', 'study_sha256': record.sha(path), 'counts': result['counts']}).decode(), end='')
