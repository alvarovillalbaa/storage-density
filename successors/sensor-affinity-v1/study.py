"""All five complete thermal channel pairs, without physical recalibration."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record
import source


def run(pin, protocol):
    rows, decisions = [], []
    for minutes, points in source.traces():
        certificate = kernel.fit(points, protocol['maximum_hull_vertices'])
        row = {'rest_label_minutes': minutes, 'source_rows': len(points), **certificate}
        rows.append(row)
        for budget in protocol['authored_bottom_channel_budgets_V']:
            compatible = certificate['minimum_uniform_residual_V'] <= Q(budget)
            decisions.append({'rest_label_minutes': minutes, 'budget_V': budget,
                'status': 'AFFINE_UNIFORM_COMPATIBLE' if compatible else 'AFFINE_UNIFORM_EXCLUDED'})
        print(json.dumps({'rest_label_minutes': minutes, 'rows': len(points), 'minimum_uniform_residual_V': str(certificate['minimum_uniform_residual_V'])}), flush=True)
    counts = {'traces': len(rows), 'source_rows': sum(r['source_rows'] for r in rows),
        'numeric_cells_reopened': 3*sum(r['source_rows'] for r in rows), 'budget_roles': len(decisions),
        'dual_points': sum(len(r['dual']) for r in rows), 'budget_statuses': dict(Counter(r['status'] for r in decisions))}
    if (counts['traces'], counts['source_rows'], counts['budget_roles']) != (5, 357830, 20):
        raise ValueError('complete source cohort')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': source.PINS,
        'counts': counts, 'rows': rows, 'budget_decisions': decisions, 'unit_roles': protocol['unit_roles'], 'limits': protocol['limits'],
        'new_measurements': 0, 'source_code_executed': False, 'calibrated_heat_flow_or_temperature': False,
        'physical_clock_synchronization': False, 'native_admission': False, 'physical_validation': False,
        'sensor_error_budget_calibrated': False, 'pooled_trace_fit': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256')
    args = parser.parse_args()
    p = record.checked(args.freeze_sha256)
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    elif record.sha(path) != args.study_sha256 or path.read_bytes() != record.encoded(result):
        raise ValueError('exact study replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': result['counts']}, sort_keys=True))
