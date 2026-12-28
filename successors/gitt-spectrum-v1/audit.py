"""Separate exact source parser and positive-series proof of every finite-mode fit."""
import argparse
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
import sys
import time
import record

def prediction(primal, proposal, alpha, y, rows, secondary):
    assert len(alpha) == len(y) == len(rows)
    masses = list(map(F, proposal['masses_V']))
    rates = [None if x is None else F(x) for x in proposal['rates_x']]
    assert len(masses) == len(rates) and all(c >= 0 for c in masses)
    finite = []
    for rate, mass in zip(rates, masses, strict=True):
        if mass:
            x = 64/min(a for a in alpha if a > 0) if rate is None else F(1, 2**32) if not rate else rate
            assert x > 0
            finite.append({'discovery_x': rate, 'finite_x': x, 'mass_V': mass})
    assert primal['finite_modes'] == record.pack(finite)
    assert F(primal['anchor_last_oriented_V']) == y[-1] and primal['offset_relative_to_last_V'] == proposal['offset_relative_to_last_V']
    assert primal['source_points_checked'] == len(y) and primal['prediction_enclosure_dyadic_bits'] == 40
    error, worst = F(0), 0
    for i, (a, value, row) in enumerate(zip(alpha, y, rows, strict=True)):
        assert len(row) == 2 and all(type(v) is int for v in row) and row[0] <= row[1]
        lo = hi = y[-1]+F(proposal['offset_relative_to_last_V'])
        for m in finite:
            left, right = secondary.ratio(a, m['finite_x'])
            lo += m['mass_V']*left
            hi += m['mass_V']*right
        lower, upper = F(row[0], 2**40), F(row[1], 2**40)
        assert lower <= lo <= hi <= upper, 'true complete-source prediction enclosure'
        residual = max(abs(lower-value), abs(upper-value))
        if residual > error:
            error, worst = residual, i
    assert F(primal['full_point_error_upper_V']) == error and primal['worst_source_index'] == worst
    assert primal['prediction_enclosure_sha256'] == record.digest(rows)
    return error

def verify(d, raw, p):
    forbidden = {record.HERE/'kernel.py', record.HERE/'study.py', record.OWNER/'successors/normalized-spectrum-v1/kernel.py', record.OWNER/'successors/positive-spectrum-v1/simplex.py'}
    assert all(not getattr(m, '__file__', None) or Path(m.__file__).resolve() not in forbidden for m in list(sys.modules.values()))
    began = time.monotonic()
    assert d['status'] == 'PASS' and d['version'] == record.VERSION and d['parent_pins'] == record.PINS
    assert d['limits'] == p['limits'] and d['units'] == p['units']
    assert d['floating_discovery_replayed'] is False and d['old_local_quartets_reused_not_recomputed'] is True and d['global_minimax_optimum_claimed'] is False
    parent = record.parent()
    traces, runs = record.source(secondary=True)
    assert d['source_traces'] == traces == parent['source_traces']
    shape = record.shape_auditor()
    cards = {}
    for run in runs:
        for orientation in p['orientations']:
            card = next(c for c in parent['shape_certificates'] if (c['run_id'], c['orientation']) == (run['run_id'], orientation))
            shape.verify_shape(run['times'], [orientation*v for v in run['voltages']], card)
            cards[(run['run_id'], orientation)] = card
    selected = [(r, s) for r in runs for s in p['orientations'] if F(cards[(r['run_id'], s)]['minimum_uniform_error_V']) <= F(p['target_budget_V'])]
    assert len(d['cases']) == len(selected)
    lines = iter(raw.decode().splitlines())
    assert next(lines) == 'run,orientation,round,source_index,lower_dyadic40,upper_dyadic40'
    secondary = record.numerical(secondary=True)
    proposals = points = modes = 0
    for case, (run, orientation) in zip(d['cases'], selected, strict=True):
        assert (case['run_id'], case['orientation'], case['source_points']) == (run['run_id'], orientation, len(run['times']))
        times = run['times']
        alpha = [(t-times[0])/(times[-1]-times[0]) for t in times]
        y = [-orientation*v for v in run['voltages']]
        assert case['normalized_times_sha256'] == record.digest(alpha)
        lower = F(cards[(run['run_id'], orientation)]['minimum_uniform_error_V'])
        assert F(case['parent_shape_lower_V']) == lower
        c = p['initial_rates']
        rates = [F(0), *sorted({F(2)**k*F(m) for k in range(c['octave_first'], c['octave_last_inclusive']+1) for m in c['multipliers']} | {F(c['extra'])}), None]
        rounds = case['rounds']
        assert 1 <= len(rounds) <= p['discovery']['maximum_rounds']
        errors = []
        for j, step in enumerate(rounds, 1):
            assert step['round'] == j and (not errors or min(errors) > F(p['target_budget_V']))
            binding = step['proposal_binding']
            n = f"results/proposals/run-{run['run_id']:03d}-s{orientation:+d}-round-{j}.json"
            path = record.HERE/n
            assert binding['path'] == n and not path.is_symlink() and record.sha(path) == binding['sha256']
            proposal = record.load(path)
            assert proposal['rates_x'] == record.pack(rates)
            initial = sorted({i for i in p['discovery']['initial_source_indices'] if i < len(y)} | {k*(len(y)-1)//8 for k in range(9)} | {len(y)-1})
            assert 1 <= len(proposal['floating_steps']) <= p['discovery']['maximum_row_generation_solves']
            for history in proposal['floating_steps']:
                ix = history['source_indices']
                assert ix == sorted(set(ix)) and set(initial) <= set(ix) and all(type(i) is int and 0 <= i < len(y) for i in ix)
            predictions = []
            for i in range(len(y)):
                fields = next(lines).split(',')
                assert fields[:4] == [str(run['run_id']), str(orientation), str(j), str(run['first_source_index']+i)] and len(fields) == 6
                predictions.append(list(map(int, fields[4:])))
            error = prediction(step['primal'], proposal, alpha, y, predictions, secondary)
            assert error >= lower
            errors.append(error)
            proposals += 1
            points += len(y)
            modes += len(step['primal']['finite_modes'])
            finite = sorted(x for x in rates if x is not None)
            rates = sorted(set(finite) | {(a+b)/2 for a, b in zip(finite, finite[1:])})+[None]
        upper = min(errors)
        assert F(case['uniform_error_upper_V']) == upper and case['selected_round'] == errors.index(upper)+1
        status = 'FINITE_POSITIVE_SPECTRUM_WITNESS' if upper <= F(p['target_budget_V']) else 'UNRESOLVED_REALIZATION'
        assert case['status'] == status and (status != 'UNRESOLVED_REALIZATION' or len(rounds) == p['discovery']['maximum_rounds'])
        assert time.monotonic()-began < p['phase_wall_seconds']
    assert next(lines, None) is None
    by_id = {(c['run_id'], c['orientation']): c for c in d['cases']}
    screens = []
    for old in parent['screens']:
        case = by_id.get((old['run_id'], old['orientation']))
        upper = None if case is None else case['uniform_error_upper_V']
        status = old['status'] if old['shape_refuted'] else 'FINITE_POSITIVE_SPECTRUM_WITNESS' if upper is not None and F(upper) <= F(old['allowance_V']) else 'UNRESOLVED_REALIZATION'
        screens.append({'shape_id': old['shape_id'], 'run_id': old['run_id'], 'orientation': old['orientation'], 'allowance_V': old['allowance_V'],
                        'parent_status': old['status'], 'finite_spectrum_error_upper_V': upper, 'status': status,
                        'newly_resolved_parent_open': old['status'] == 'SHAPE_COMPATIBLE_SPECTRUM_UNRESOLVED' and status == 'FINITE_POSITIVE_SPECTRUM_WITNESS'})
    counts = {'source_rows': 176320, 'rest_runs': len(runs), 'rest_samples': sum(t['rest_samples'] for t in traces),
              'parent_shape_roles': len(cards), 'parent_screen_roles': len(screens), 'searched_run_orientation_roles': len(selected),
              'captured_proposals': proposals, 'full_source_prediction_checks': points, 'finite_mode_roles': modes,
              'case_statuses': dict(sorted(Counter(c['status'] for c in d['cases']).items())),
              'screen_statuses': dict(sorted(Counter(s['status'] for s in screens).items())),
              'newly_resolved_parent_open_screens': sum(s['newly_resolved_parent_open'] for s in screens)}
    assert d['screens'] == screens and d['counts'] == counts and counts['rest_samples'] == 159596
    compressed = record.compress(raw)
    assert d['predictions'] == {'path': 'results/predictions.csv.gz', 'canonical_sha256': record.hashlib.sha256(raw).hexdigest(),
                                'gzip_sha256': record.hashlib.sha256(compressed).hexdigest(), 'canonical_bytes': len(raw), 'gzip_bytes': len(compressed)}
    return {'status': 'PASS', 'version': record.VERSION, 'study_sha256': record.digest(d), 'counts': counts,
            'independent_source_numeric_cells': 528960, 'old_shape_primal_duals_rechecked': 380,
            'old_shape_source_point_checks': 319192, 'full_source_finite_primal_checks': points,
            'new_primary_or_floating_discovery_imported': False, 'old_local_quartet_decisions_recomputed': False,
            'physical_validation': False, 'formal_proof_checker': False}

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    assert record.sha(record.HERE/'results/study.json') == args.study_sha256
    result = verify(record.load(record.HERE/'results/study.json'), record.tape(record.HERE/'results/predictions.csv.gz'), p)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.audit_sha256 and record.load(path) == result
    print(record.encoded(result).decode(), end='')
