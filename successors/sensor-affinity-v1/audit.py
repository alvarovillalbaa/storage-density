"""Whole-row primal check and finite signed-measure lower proof, no optimizer."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import sys
import record
import source


def need(value, message):
    if not value:
        raise ValueError(message)


def exact(value):
    need(type(value) is str, 'exact rational string')
    q = Q(value)
    need(str(q) == value, 'canonical rational')
    return q


def certificate(points, result):
    """Bound every literal target residual and prove a global affine lower."""
    need(set(result) == {'slope_V_per_V', 'offset_V', 'minimum_uniform_residual_V',
        'positive_extreme_source_row', 'negative_extreme_source_row', 'dual'}, 'certificate schema')
    a, b, error = [exact(result[n]) for n in ['slope_V_per_V', 'offset_V', 'minimum_uniform_residual_V']]
    need(error >= 0, 'nonnegative residual')
    largest = smallest = None
    high_row = low_row = None
    by_row = {}
    for x, y, row in points:
        need(type(row) is int and row not in by_row, 'unique integer source row')
        by_row[row] = (x, y)
        residual = y-a*x-b
        need(-error <= residual <= error, 'whole-source primal residual')
        if largest is None or residual > largest:
            largest, high_row = residual, row
        if smallest is None or residual < smallest:
            smallest, low_row = residual, row
    need(largest == error and smallest == -error, 'attained two-sided extrema')
    need(type(result['positive_extreme_source_row']) is int and type(result['negative_extreme_source_row']) is int,
         'extreme source row types')
    need(result['positive_extreme_source_row'] == high_row and result['negative_extreme_source_row'] == low_row,
         'earliest source residual extrema')
    mass = moment = objective = norm = Q(0)
    seen = set()
    need(type(result['dual']) is list and len(result['dual']) <= 4, 'finite dual point cap')
    for entry in result['dual']:
        need(set(entry) == {'source_row', 'weight', 'sensor_top_V', 'sensor_bottom_V'}, 'dual schema')
        row = entry['source_row']
        need(type(row) is int and row in by_row and row not in seen, 'dual raw row identity')
        seen.add(row)
        x, y = by_row[row]
        need((exact(entry['sensor_top_V']), exact(entry['sensor_bottom_V'])) == (x, y), 'dual literal source coordinates')
        w = exact(entry['weight'])
        need(w != 0, 'nonzero retained dual weight')
        mass += w
        moment += w*x
        objective += w*y
        norm += abs(w)
    need(mass == 0 and moment == 0 and norm <= 1, 'dual cancellation and norm')
    need(objective == error, 'matching global dual lower')
    return {'row_residuals': len(points), 'dual_points': len(seen), 'dual_cancellation_equations': 2,
            'minimum_uniform_residual_V': error}


def verify(report, pin, study_sha):
    p = record.checked(pin)
    need(not any(n in sys.modules for n in ['kernel', 'study']), 'primary optimizer imported')
    need(report['version'] == record.VERSION and report['status'] == 'PASS' and report['freeze_sha256'] == pin, 'header')
    need(report['parent_pins'] == source.PINS and report['unit_roles'] == p['unit_roles'] and report['limits'] == p['limits'], 'source/units/limits')
    need(type(report['new_measurements']) is int and report['new_measurements'] == 0, 'new measurements')
    flags = ['source_code_executed', 'calibrated_heat_flow_or_temperature', 'physical_clock_synchronization',
             'native_admission', 'physical_validation', 'sensor_error_budget_calibrated', 'pooled_trace_fit']
    for key in flags:
        need(report[key] is False, 'unsupported claim:'+key)
    need(report['operating_authority'] == 'none', 'authority')
    need(len(report['rows']) == 5, 'complete trace count')
    expected_decisions, work = [], Counter()
    for result, (minutes, points) in zip(report['rows'], source.traces(independent=True), strict=True):
        need(result['rest_label_minutes'] == minutes and type(result['rest_label_minutes']) is int and result['source_rows'] == len(points), 'complete source role')
        need(set(result) == {'rest_label_minutes', 'source_rows', 'slope_V_per_V', 'offset_V', 'minimum_uniform_residual_V',
            'positive_extreme_source_row', 'negative_extreme_source_row', 'dual'}, 'whole row schema')
        proof = {key: value for key, value in result.items() if key not in ['rest_label_minutes', 'source_rows']}
        checked = certificate(points, proof)
        for key in ['row_residuals', 'dual_points', 'dual_cancellation_equations']:
            work[key] += checked[key]
        for budget in p['authored_bottom_channel_budgets_V']:
            status = 'AFFINE_UNIFORM_COMPATIBLE' if checked['minimum_uniform_residual_V'] <= Q(budget) else 'AFFINE_UNIFORM_EXCLUDED'
            expected_decisions.append({'rest_label_minutes': minutes, 'budget_V': budget, 'status': status})
    need(report['budget_decisions'] == expected_decisions, 'all authored budget roles')
    counts = {'traces': 5, 'source_rows': work['row_residuals'], 'numeric_cells_reopened': 3*work['row_residuals'],
        'budget_roles': len(expected_decisions), 'dual_points': work['dual_points'],
        'budget_statuses': dict(Counter(r['status'] for r in expected_decisions))}
    need(report['counts'] == counts and counts['source_rows'] == 357830 and counts['budget_roles'] == 20, 'whole cohort summary')
    need(set(report) == {'version', 'status', 'freeze_sha256', 'parent_pins', 'counts', 'rows', 'budget_decisions', 'unit_roles',
        'limits', 'new_measurements', 'operating_authority', *flags}, 'whole report schema')
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_sha,
        'counts': counts, 'independent_checks': dict(work), 'primary_optimizer_imported': False,
        'independent_number_reader': 'lexical hexadecimal to rational', 'shared_source_and_Fraction_arithmetic': True,
        'formal_program_proof': False, 'physical_validation': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256')
    args = parser.parse_args()
    need(record.sha(record.HERE/'results/study.json') == args.study_sha256, 'external study identity')
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-audit-attempt.json', {'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256, 'preserve_on_failure': True})
    value = verify(record.load(record.HERE/'results/study.json'), args.freeze_sha256, args.study_sha256)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, value)
    elif record.sha(path) != args.audit_sha256 or path.read_bytes() != record.encoded(value):
        raise ValueError('exact audit replay differs')
    print(json.dumps({'status': 'PASS', 'sha256': record.sha(path), 'counts': value['counts']}, sort_keys=True))
