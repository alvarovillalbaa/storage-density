"""Separate rational arithmetic verifies every all-rate cell and full-point primal."""
import argparse
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
import importlib.util
import json
import time
import record


def outward(lo, hi, bits):
    scale = 1 << bits
    return F((lo * scale).__floor__(), scale), F((hi * scale).__ceil__(), scale)


@lru_cache(maxsize=131072)
def expminus(x):
    x = F(x)
    assert x >= 0
    if not x:
        return F(1), F(1)
    if x >= 80:
        return F(0), F(1, 1 << 80)
    y, count = x, 0
    while y > F(1, 4):
        y /= 2
        count += 1
    term = total = F(1)
    for j in range(1, 49):
        term *= y / j
        total += term
    tail = term * y / 49 / (1 - y / 50)
    lo, hi = outward(1 / (total + tail), 1 / total, 128)
    for _ in range(count):
        lo, hi = outward(lo * lo, hi * hi, 128)
    return max(F(0), lo), min(F(1), hi)


@lru_cache(maxsize=131072)
def ratio(a, x):
    a = F(a)
    assert 0 <= a <= 1
    if not a:
        return F(1), F(1)
    if a == 1 or x is None:
        return F(0), F(0)
    x = F(x)
    assert x >= 0
    if not x:
        return 1 - a, 1 - a
    first, last = expminus(a * x), expminus(x)
    assert last[1] < 1
    return outward(max(F(0), (first[0] - last[1]) / (1 - last[0])),
        min(F(1), (first[1] - last[0]) / (1 - last[1])), 80)


def point(q, alpha, x):
    lo = hi = F(0)
    for i, w in q:
        a, b = ratio(alpha[i], x)
        lo += w * (a if w >= 0 else b)
        hi += w * (b if w >= 0 else a)
    return lo, hi


def certificate(c, proposal, alpha, y, p):
    rates = [None if x is None else F(x) for x in proposal['rates_x']]
    masses = list(map(F, proposal['masses_V']))
    assert len(rates) == len(masses) and all(x >= 0 for x in masses)
    finite, fast = [], 64 / min(a for a in alpha if a > 0)
    for x, mass in zip(rates, masses):
        if mass:
            finite.append({'discovery_x': None if x is None else str(x),
                'finite_x': str(fast if x is None else F(1, 1 << 32) if x == 0 else x), 'mass_V': str(mass)})
    primal = c['primal']
    assert primal['finite_modes'] == finite, 'finite positive mode conversion'
    assert F(primal['anchor_last_oriented_V']) == y[-1] and primal['offset_relative_to_last_V'] == proposal['offset_relative_to_last_V']
    assert primal['source_points_checked'] == len(y) and primal['prediction_enclosure_dyadic_bits'] == 40
    predictions = primal['prediction_enclosures']
    assert len(predictions) == len(y) and record.digest(predictions) == primal['prediction_enclosure_sha256']
    maximum, worst = F(0), 0
    for i, (a, value, row) in enumerate(zip(alpha, y, predictions, strict=True)):
        assert len(row) == 2 and all(type(v) is int for v in row) and row[0] <= row[1]
        lo = hi = y[-1] + F(proposal['offset_relative_to_last_V'])
        for mode in finite:
            left, right = ratio(a, F(mode['finite_x']))
            lo += F(mode['mass_V']) * left
            hi += F(mode['mass_V']) * right
        left, right = F(row[0], 1 << 40), F(row[1], 1 << 40)
        assert left <= lo <= hi <= right, 'full-point true prediction enclosure'
        error = max(abs(left - value), abs(right - value))
        if error > maximum:
            maximum, worst = error, i
    assert F(primal['full_point_error_upper_V']) == maximum and primal['worst_source_index'] == worst
    q = [[i, F(v)] for i, v in proposal['raw_signed_weights']]
    assert len({i for i, v in q}) == len(q) and all(type(i) is int and 0 <= i < len(y) for i, v in q)
    assert sum(v for i, v in q) == 0 and sum(abs(v) for i, v in q) <= 1
    cover = c['cover']
    points = [None if x is None else F(x) for x in cover['breakpoints_x']]
    assert points[0] == 0 and points[-1] is None and all(x is not None for x in points[:-1])
    assert all(a < b for a, b in zip(points[:-2], points[1:-1]))
    assert len(points) - 1 == cover['leaves'] <= p['cover']['maximum_leaves_per_nonempty_seed']
    B, lower, gap = map(F, [cover['B_upper'], cover['nonnegative_max_lower'], cover['B_gap']])
    assert 0 <= lower <= B and gap == B - lower
    if q:
        config = p['cover']
        initial = {F(0), F(2)**config['octave_last_exclusive']} | {F(2)**k * (1 + F(j, config['subdivisions_per_octave']))
            for k in range(config['octave_first'], config['octave_last_exclusive']) for j in range(config['subdivisions_per_octave'])}
        assert initial.issubset(set(points[:-1])), 'complete all-rate initial cover'
        expected = 'RESOLVED_REPAIR_GAP' if gap <= F(config['nonnegative_B_gap_target']) else 'COVER_GAP_OPEN_VALID_UPPER'
        assert cover['status'] == expected and (expected == 'RESOLVED_REPAIR_GAP' or cover['leaves'] == config['maximum_leaves_per_nonempty_seed'])
    else:
        assert points == [0, None] and cover['status'] == 'EXACT_EMPTY_DUAL' and B == lower == 0
    witness = cover['lower_witness']
    if witness['kind'] == 'ZERO_FLOOR':
        assert lower == 0 and witness['x'] is None
    else:
        x = None if witness['x'] is None else F(witness['x'])
        assert witness['kind'] == 'POINT' and x in points and point(q, alpha, x)[0] >= lower
    for left, right in zip(points, points[1:]):
        upper = sum(w * (ratio(alpha[i], left)[1] if w >= 0 else ratio(alpha[i], right)[0]) for i, w in q)
        assert upper <= B, 'every continuous finite/infinite rate cell'
    repaired = dict(q)
    repaired[0] = repaired.get(0, F(0)) - B
    repaired[len(y) - 1] = repaired.get(len(y) - 1, F(0)) + B
    result = [[i, v / (1 + 2 * B)] for i, v in sorted(repaired.items()) if v]
    assert c['repaired_weights'] == record.pack(result) and sum(abs(v) for i, v in result) <= 1 and sum(v for i, v in result) == 0
    objective = sum(v * y[i] for i, v in result)
    assert F(c['all_rate_error_lower_V']) == objective
    return maximum, objective


def verify(d, p):
    began = time.monotonic()
    assert d['status'] == 'PASS' and d['version'] == record.VERSION and d['limits'] == p['limits']
    assert d['floating_discovery_replayed'] is False and d['global_minimax_optimum_claimed'] is False
    parent_path = record.OWNER / 'successors/continuum-dual-v1/results/study.json'
    assert d['parent_report_sha256'] == record.sha(parent_path)
    parents = {r['trace_id']: r for r in record.load(parent_path)['windows'] if r['window_id'] == 'full_0_24h'}
    spec = importlib.util.spec_from_file_location('_normalized_audit_sources', record.OWNER / 'successors/positive-spectrum-v1/sources.py')
    old_sources = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old_sources)
    traces = old_sources.secondary().source()
    budget = F(p['budget_V'])
    assert len(d['cases']) == len(traces) == 18
    for r, trace in zip(d['cases'], traces, strict=True):
        assert r['trace_id'] == trace['id'] and r['canonical_time_voltage_sha256'] == trace['canonical_time_voltage_sha256']
        sign = 1 if trace['conditioning'] == 'charge' else -1
        y = [sign * v for v in trace['voltages']]
        times = trace['times']
        alpha = [(t - times[0]) / (times[-1] - times[0]) for t in times]
        assert r['orientation'] == sign and r['source_points'] == len(y) and r['normalized_times_sha256'] == record.digest(alpha)
        old = parents[trace['id']]
        lo, hi = map(F, old['minimum_uniform_error_bounds_V'])
        targeted = lo <= budget < hi
        assert r['parent_bounds_V'] == old['minimum_uniform_error_bounds_V'] and r['targeted_parent_open'] == targeted
        future, violation = y[-1], F(0)
        for value in reversed(y):
            violation = max(violation, future - value)
            future = max(future, value)
        span = max(y) - min(y)
        boundary = r['strict_boundary']
        assert F(boundary['maximum_monotonic_violation_V']) == violation and F(boundary['full_source_range_V']) == span
        pair = boundary['pair_indices']
        if violation:
            i, j = pair
            assert 0 <= i < j < len(y) and y[j] - y[i] == violation
        else:
            assert pair is None
        strict = violation == 2 * budget and span > 2 * budget
        assert boundary['nonattainment_exclusion'] == strict
        status = 'REFUTED_ALL_POSITIVE_RATES' if lo > budget else 'FINITE_POSITIVE_SPECTRUM_WITNESS' if hi <= budget else 'BOUNDARY_NONATTAINMENT_EXCLUSION' if strict else 'UNRESOLVED_REALIZATION'
        if status != 'UNRESOLVED_REALIZATION':
            assert not r['rounds']
        else:
            assert r['rounds'], 'every unresolved nonboundary role receives a proposal'
        config = p['initial_rates']
        rates = [F(0), *sorted({F(2)**k * F(m) for k in range(config['octave_first'], config['octave_last_inclusive'] + 1) for m in config['multipliers']} | {F(config['extra'])}), None]
        assert len(rates) == 45 and len(r['rounds']) <= p['discovery']['maximum_rounds_per_open_role']
        for j, item in enumerate(r['rounds']):
            assert status == 'UNRESOLVED_REALIZATION' and item['round'] == j + 1
            proposal = item['proposal']
            assert proposal['rates_x'] == record.pack(rates)
            for step in proposal['floating_steps']:
                indices = step['source_indices']
                assert indices == sorted(set(indices)) and set(p['discovery']['initial_source_indices']).issubset(indices)
                assert all(type(i) is int and 0 <= i < len(y) for i in indices)
            assert 1 <= len(proposal['floating_steps']) <= p['discovery']['maximum_row_generation_solves']
            upper, lower = certificate(item['certificate'], proposal, alpha, y, p)
            lo, hi = max(lo, lower), min(hi, upper)
            assert lo <= hi
            status = 'REFUTED_ALL_POSITIVE_RATES' if lo > budget else 'FINITE_POSITIVE_SPECTRUM_WITNESS' if hi <= budget else 'UNRESOLVED_REALIZATION'
            w = item['certificate']['cover']['lower_witness']
            before = rates
            if w['kind'] == 'POINT' and w['x'] is not None and F(w['x']) > 0:
                x = F(w['x'])
                rates = sorted({a for a in rates if a is not None} | {x * F(3, 4), x, x * F(5, 4)}) + [None]
            if status == 'UNRESOLVED_REALIZATION' and j + 1 == len(r['rounds']):
                assert len(r['rounds']) == p['discovery']['maximum_rounds_per_open_role'] or rates == before, 'registered search stopping'
        assert r['uniform_error_bounds_V'] == record.pack([lo, hi]) and r['status'] == status
        assert r['parent_certificates_reused'] is True and r['newly_resolved_parent_open'] == (targeted and status != 'UNRESOLVED_REALIZATION')
        if time.monotonic() - began > p['phase_wall_seconds']:
            raise ValueError('audit wall budget')
    rounds = [q for r in d['cases'] for q in r['rounds']]
    counts = {'source_traces': len(traces), 'source_points': sum(len(t['times']) for t in traces), 'roles': 18,
        'parent_open_roles': sum(r['targeted_parent_open'] for r in d['cases']), 'parent_closed_roles_reused': sum(not r['targeted_parent_open'] for r in d['cases']),
        'numerical_search_roles': sum(bool(r['rounds']) for r in d['cases']), 'discovery_rounds': len(rounds),
        'full_point_primal_checks': sum(q['certificate']['primal']['source_points_checked'] for q in rounds),
        'continuous_rate_cells': sum(q['certificate']['cover']['leaves'] for q in rounds),
        'finite_mode_roles': sum(len(q['certificate']['primal']['finite_modes']) for q in rounds),
        'newly_resolved_parent_open': sum(r['newly_resolved_parent_open'] for r in d['cases']),
        'statuses': dict(Counter(r['status'] for r in d['cases']))}
    assert d['counts'] == counts and counts['source_points'] == 25938 and counts['parent_open_roles'] == 10
    return {'status': 'PASS', 'version': record.VERSION, 'counts': counts, 'primary_kernel_tableau_or_discovery_imported': False,
        'full_point_prediction_enclosures_verified': counts['full_point_primal_checks'], 'continuous_rate_cells_verified': counts['continuous_rate_cells'],
        'old_closed_certificates_reused_not_globally_recomputed': True, 'floating_discovery_replayed': False, 'physical_validation': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    source = record.HERE / 'results/study.json'
    assert record.sha(source) == a.study_sha256
    result = verify(record.load(source), p)
    result['study_sha256'] = a.study_sha256
    target = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.write(target, result)
    else:
        assert record.sha(target) == a.audit_sha256 and target.read_bytes() == record.encoded(result)
    print(json.dumps({'status': 'PASS', 'audit_sha256': record.sha(target), 'counts': result['counts']}))
