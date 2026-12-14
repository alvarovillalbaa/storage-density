"""Independent positive-series endpoint audit; captured search is not imported."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
import time
import record
import sources

numeric = sources.module('_profile_independent_numeric', record.OWNER / 'successors/normalized-spectrum-v1/audit.py')
SCALE = 1 << 40


def keys(d, names):
    assert set(d) == set(names.split()), 'record shape'


def grid(x):
    v = F(x)
    assert (v * SCALE).denominator == 1, 'outward dyadic bound'
    return v


def bases_for(alpha, primal, mode):
    assert len(alpha) == len(primal['prediction_enclosures']) and primal['prediction_enclosure_dyadic_bits'] == 40
    mass, current = F(mode['mass_V']), F(mode['finite_x'])
    assert mass > 0 and current > 0
    result = []
    for a, (lo, hi) in zip(alpha, primal['prediction_enclosures'], strict=True):
        left, right = numeric.ratio(a, current)
        result.append((F(lo, SCALE) - mass * right, F(hi, SCALE) - mass * left))
    return result


def prediction(alpha, bases, mass, x, i):
    lo, hi = numeric.ratio(alpha[i], x)
    return bases[i][0] + mass * lo, bases[i][1] + mass * hi


def check_card(c, alpha, values, bases, mass, x, budget):
    keys(c, 'x kind error_upper_V source_points_checked worst_source_index feasible above_corridor_margin_lower_V above_corridor_source_index below_corridor_margin_lower_V below_corridor_source_index')
    assert c['x'] is None if x is None else F(c['x']) == x
    assert c['kind'] == ('INFINITE_LIMIT' if x is None else 'ZERO_LIMIT' if x == 0 else 'FINITE')
    assert x is None or x >= 0
    bound = grid(c['error_upper_V'])
    assert bound >= 0 and type(c['feasible']) is bool and c['feasible'] == (bound <= budget)
    assert c['source_points_checked'] == len(values)
    assert type(c['worst_source_index']) is int and 0 <= c['worst_source_index'] < len(values)
    # The primary argmax is retained as history; independent arithmetic verifies
    # the stated global upper, without asserting that the two argmaxes agree.
    for i, y in enumerate(values):
        lo, hi = prediction(alpha, bases, mass, x, i)
        assert max(abs(lo - y), abs(hi - y)) <= bound, ('endpoint upper', i)
    for label, above in [('above', True), ('below', False)]:
        margin = grid(c[label + '_corridor_margin_lower_V'])
        index = c[label + '_corridor_source_index']
        assert margin >= 0 and (index is None or type(index) is int and 0 <= index < len(values))
        if margin:
            assert index is not None
            lo, hi = prediction(alpha, bases, mass, x, index)
            exact_lower = lo - values[index] - budget if above else values[index] - budget - hi
            assert margin <= exact_lower, 'directional closure exclusion'


def check_outer(c, alpha, values, bases, mass, x, index, direction, budget):
    keys(c, 'x source_index direction margin_lower_V excluded')
    assert F(c['x']) == x > 0 and c['source_index'] == index and c['direction'] == direction
    assert type(index) is int and 0 <= index < len(values)
    lo, hi = prediction(alpha, bases, mass, x, index)
    margin = grid(c['margin_lower_V'])
    assert margin <= (lo - values[index] - budget if direction == 'LOWER_RATE' else values[index] - budget - hi)
    assert type(c['excluded']) is bool and c['excluded'] == (margin > 0)


def check_side(s, alpha, values, bases, mass, current, direction, budget, p):
    keys(s, 'direction status closure inner_x outer_x proposal attempts relative_boundary_gap')
    assert s['direction'] == direction
    limit = F(0) if direction == 'LOWER_RATE' else None
    check_card(s['closure'], alpha, values, bases, mass, limit, budget)
    margin_key = ('above' if direction == 'LOWER_RATE' else 'below') + '_corridor_margin_lower_V'
    def same(v, x):
        return v is None if x is None else v is not None and F(v) == x
    if s['closure']['feasible']:
        assert s['status'] == 'LIMIT_COMPATIBLE' and same(s['inner_x'], limit) and same(s['outer_x'], limit)
        assert s['proposal'] is None and s['attempts'] == [] and F(s['relative_boundary_gap']) == 0
        return
    if F(s['closure'][margin_key]) <= 0:
        assert s['status'] == 'UNRESOLVED_CLOSURE' and F(s['inner_x']) == current and same(s['outer_x'], limit)
        assert s['proposal'] is None and s['attempts'] == [] and s['relative_boundary_gap'] is None
        return
    proposal = s['proposal']
    keys(proposal, 'status root_x candidates')
    candidates = proposal['candidates']
    if proposal['status'] == 'BRACKET_LIMIT':
        assert proposal['root_x'] is None and candidates == []
    else:
        assert proposal['status'] == 'PROPOSED' and F(proposal['root_x']) > 0
        assert 0 < len(candidates) <= len(p['discovery']['relative_backoffs'])
    previous_backoff = -1
    for c in candidates:
        keys(c, 'backoff inner_x outer_x outer_source_index')
        position = p['discovery']['relative_backoffs'].index(c['backoff'])
        assert position > previous_backoff
        previous_backoff = position
        inner, outer = F(c['inner_x']), F(c['outer_x'])
        assert (0 < outer < inner <= current) if direction == 'LOWER_RATE' else (current <= inner < outer)
        assert type(c['outer_source_index']) is int and 0 <= c['outer_source_index'] < len(values)
    assert len(s['attempts']) <= len(candidates)
    certified = False
    for j, a in enumerate(s['attempts']):
        keys(a, 'inner outer backoff')
        c = candidates[j]
        assert a['backoff'] == c['backoff']
        check_card(a['inner'], alpha, values, bases, mass, F(c['inner_x']), budget)
        check_outer(a['outer'], alpha, values, bases, mass, F(c['outer_x']), c['outer_source_index'], direction, budget)
        certified = a['inner']['feasible'] and a['outer']['excluded']
        assert not certified or j == len(s['attempts']) - 1, 'stop at first certified pair'
    if certified:
        last = s['attempts'][-1]
        inner, outer = F(last['inner']['x']), F(last['outer']['x'])
        assert s['status'] == 'BOUNDARY_ENCLOSED' and F(s['inner_x']) == inner and F(s['outer_x']) == outer
        assert F(s['relative_boundary_gap']) == abs(inner - outer) / inner
    else:
        assert len(s['attempts']) == len(candidates)
        assert s['status'] == 'UNRESOLVED_BOUNDARY' and F(s['inner_x']) == current and same(s['outer_x'], limit)
        assert s['relative_boundary_gap'] is None


def classify(lower, upper):
    if any(s['status'].startswith('UNRESOLVED') for s in [lower, upper]):
        return 'PROFILE_PARTIALLY_ENCLOSED'
    slow, fast = lower['status'] == 'LIMIT_COMPATIBLE', upper['status'] == 'LIMIT_COMPATIBLE'
    return 'ALL_POSITIVE_RATES' if slow and fast else 'UNBOUNDED_SLOW_RAY' if slow else 'UNBOUNDED_FAST_RAY' if fast else 'BOUNDED_PROFILE_ENCLOSED'


def verify(p, d):
    began = time.monotonic()
    keys(d, 'status version parent_report_sha256 parent_ledger profiles counts limits floating_discovery_replayed')
    assert d['status'] == 'PASS' and d['version'] == record.VERSION
    assert d['parent_report_sha256'] == '25566a8d73aa3ad60a963fc71dbc600abb99b8b023c067d4fe7d3ed701c25f7d'
    assert d['limits'] == p['limits'] and d['floating_discovery_replayed'] is False
    parent, cohort = sources.parent(), sources.traces(True)
    traces = {t['id']: t for t in cohort}
    budget, ledger, ordered = F(p['budget_V']), [], []
    cards, sides, outer_checks = [], [], 0
    profiles = iter(d['profiles'])
    for case in parent['cases']:
        eligible = case['status'] == 'FINITE_POSITIVE_SPECTRUM_WITNESS' and bool(case['rounds'])
        primal = case['rounds'][-1]['certificate']['primal'] if eligible else None
        ledger.append({'trace_id': case['trace_id'], 'parent_status': case['status'], 'profiled_new_normalized_witness': eligible,
            'mode_count': len(primal['finite_modes']) if eligible else 0})
        if not eligible:
            continue
        t = traces[case['trace_id']]
        assert t['canonical_time_voltage_sha256'] == case['canonical_time_voltage_sha256']
        y = [case['orientation'] * v for v in t['voltages']]
        T = t['times'][-1] - t['times'][0]
        alpha = [(x - t['times'][0]) / T for x in t['times']]
        for j, mode in enumerate(primal['finite_modes']):
            r = next(profiles)
            keys(r, 'profile_id trace_id mode_index canonical_time_voltage_sha256 source_points window_duration_h mass_V current_x mass_at_least_budget accepted_parent_prediction_sha256 baseline lower upper status fast_unbounded slow_unbounded simultaneous_parameter_box original_amplitude_or_asymptote_fixed')
            mass, current = F(mode['mass_V']), F(mode['finite_x'])
            assert r['profile_id'] == case['trace_id'] + ':mode:' + str(j) and r['trace_id'] == case['trace_id'] and r['mode_index'] == j
            assert r['canonical_time_voltage_sha256'] == t['canonical_time_voltage_sha256'] and r['source_points'] == len(y)
            assert F(r['window_duration_h']) == T and F(r['mass_V']) == mass and F(r['current_x']) == current
            assert r['mass_at_least_budget'] == (mass >= budget)
            assert r['accepted_parent_prediction_sha256'] == primal['prediction_enclosure_sha256']
            assert r['simultaneous_parameter_box'] is False and r['original_amplitude_or_asymptote_fixed'] is False
            bases = bases_for(alpha, primal, mode)
            check_card(r['baseline'], alpha, y, bases, mass, current, budget)
            assert r['baseline']['feasible']
            for key, direction in [('lower', 'LOWER_RATE'), ('upper', 'UPPER_RATE')]:
                check_side(r[key], alpha, y, bases, mass, current, direction, budget, p)
                sides.append(r[key])
                cards.append(r[key]['closure'])
                cards.extend(a['inner'] for a in r[key]['attempts'])
                outer_checks += len(r[key]['attempts'])
            cards.append(r['baseline'])
            assert F(r['lower']['inner_x']) <= current and (r['upper']['inner_x'] is None or current <= F(r['upper']['inner_x']))
            assert r['status'] == classify(r['lower'], r['upper'])
            assert r['fast_unbounded'] == (r['upper']['status'] == 'LIMIT_COMPATIBLE')
            assert r['slow_unbounded'] == (r['lower']['status'] == 'LIMIT_COMPATIBLE')
            ordered.append(r)
            if time.monotonic() - began > p['phase_wall_seconds']:
                raise ValueError('independent phase wall budget')
    assert next(profiles, None) is None and d['parent_ledger'] == ledger
    expected = {'source_traces': len(cohort), 'source_voltage_samples': sum(len(t['times']) for t in cohort), 'parent_roles_retained': len(ledger),
        'profiled_new_witnesses': sum(r['profiled_new_normalized_witness'] for r in ledger), 'profiles': len(ordered),
        'mode_source_point_roles': sum(r['source_points'] for r in ordered), 'full_endpoint_cards': len(cards),
        'full_endpoint_source_checks': sum(c['source_points_checked'] for c in cards), 'finite_boundary_attempts': outer_checks,
        'finite_boundary_brackets': sum(s['status'] == 'BOUNDARY_ENCLOSED' for s in sides),
        'compatible_limit_sides': sum(s['status'] == 'LIMIT_COMPATIBLE' for s in sides),
        'unresolved_sides': sum(s['status'].startswith('UNRESOLVED') for s in sides),
        'fast_unbounded_profiles': sum(r['fast_unbounded'] for r in ordered), 'slow_unbounded_profiles': sum(r['slow_unbounded'] for r in ordered),
        'fast_unbounded_mass_at_least_budget': sum(r['fast_unbounded'] and r['mass_at_least_budget'] for r in ordered),
        'slow_unbounded_mass_at_least_budget': sum(r['slow_unbounded'] and r['mass_at_least_budget'] for r in ordered),
        'statuses': dict(Counter(r['status'] for r in ordered))}
    assert d['counts'] == expected
    assert (len(cohort), expected['source_voltage_samples'], len(ledger), expected['profiled_new_witnesses'], len(ordered), expected['mode_source_point_roles']) == (18, 25938, 18, 9, 68, 97988)
    return {'status': 'PASS', 'version': record.VERSION, 'counts': expected,
        'independent_source_voltage_samples': expected['source_voltage_samples'], 'independent_full_endpoint_source_checks': expected['full_endpoint_source_checks'],
        'independent_outer_point_checks': outer_checks, 'independent_numeric_implementation_reused': True,
        'primary_numeric_or_search_imported': False, 'captured_floating_proposals_recomputed': False,
        'parent_primal_proof_reused': True, 'physical_RC_identified': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    assert record.sha(record.HERE / 'results/study.json') == a.study_sha256
    d = verify(p, record.load(record.HERE / 'results/study.json'))
    path = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.write(path, d)
    else:
        assert record.sha(path) == a.audit_sha256 and path.read_bytes() == record.encoded(d)
    print(json.dumps(d))
