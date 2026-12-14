"""Check plateau integrals, exact support signs and source labels independently."""
from collections import Counter
from fractions import Fraction as Q

import record


def verify_ramp(trial, w, r, entropy_gate_lower):
    lo, hi = map(Q, trial['composition_interval_at_lower_mean'])
    left, right = map(Q, trial['plateau_lengths'])
    t = Q(trial['ramp_width'])
    s = Q(trial['slope_lower'])
    gain = Q(trial['bulk_saving_lower'])
    chord = Q(trial['chord_gap_upper'])
    b = Q(trial['strict_negative_energy_b'])
    assert 0 < lo < r < hi < 1 and hi+r == 1
    assert min(left, right, t) > 0 and left+t+right == 1
    assert left*lo + t*(lo+hi)/2 + right*hi == r
    assert s == (Q(1, 2)-r)*entropy_gate_lower > 0
    step = r-lo
    assert step == min(r/2, s*r/8) and s-4*step/r >= s/2
    assert gain == (left+t/2) * step * s/2
    assert chord == (2*w-4) * (hi-lo)**2/12
    assert t == min(left+t/2, right+t/2, gain/(2*chord))
    bulk_upper = -gain+t*chord
    gradient_upper = (hi-lo)**2/(18*t)
    assert bulk_upper < 0 and b > 0 and bulk_upper+b*gradient_upper <= 0
    assert b*gradient_upper == gain/2
    return b


def verify_separation(separation, w, r, b, steps):
    lower, upper = map(Q, separation['peak_at_lower_mean_exceeds_root_in'])
    span = (Q(1, 2)-r)/(2**steps)
    assert r <= lower < upper <= Q(1, 2) and upper-lower == span
    assert ((lower-r)/span).denominator == 1
    coefficient = 2*w-b
    assert coefficient*lower*(1-lower) <= 1 < coefficient*upper*(1-upper)
    a = Q(separation['excursion_toward_half_strict_lower'])
    assert a == max(lower-r, 1/coefficient-r*(1-r)) > 0
    assert Q(separation['active_at_or_above_b']) == b
    variance = Q(separation['composition_variance_strict_lower'])
    assert variance > 0 and variance * 20*(w-2) == 3*b*a*a


def verify_view(old, reported, steps):
    w, m = Q(old['w']), Q(old['mean'])
    pre, ceiling = map(Q, old['new_critical_b_interval'])
    lower, upper = map(Q, reported['critical_interval'])
    assert reported['view_id'] == old['view_id'] and Q(reported['w']) == w and Q(reported['mean']) == m
    assert list(map(Q, reported['parent_critical_interval'])) == [pre, ceiling] and upper == ceiling
    linear = max(Q(0), (2*w*m*(1-m)-1)/(m*(1-m)))
    assert Q(reported['local_positive_boundary']) == linear
    category = old['all_field_critical_status']
    if category == record.OPEN:
        r = min(m, 1-m)
        b = verify_ramp(reported['ramp'], w, r, Q(old['parent_sufficient_boundary'][0]))
        assert lower == max(pre, linear, b) and 0 < lower < upper < 2*w-4
        if lower > linear:
            disposition = record.COEXISTS
            verify_separation(reported['separation'], w, r, lower, steps)
        else:
            disposition = record.UNRESOLVED
            assert reported['separation'] is None
    else:
        assert reported['ramp'] is reported['separation'] is None and lower == pre == upper
        if category == record.ZERO:
            assert lower == 0
            disposition = 'NO_POSITIVE_CRITICAL_POINT'
        else:
            assert category == record.HALF_POSITIVE and m == Q(1, 2) and lower == linear > 0
            disposition = 'MEAN_HALF_UNIFORM_UNIQUE_AT_CRITICAL'
    assert reported['coexistence_status'] == disposition


def evaluate(report, pin, report_sha, p):
    source, states = record.sources(p)
    head = record.header(pin, p)
    assert all(report[k] == v for k, v in head.items())
    rows = report['views']
    assert report['inherited_states'] == states and len(rows) == len(source)
    dispositions = Counter()
    trial_supports, increased, positive = {}, 0, 0
    for old, actual in zip(source, rows, strict=True):
        verify_view(old, actual, p['root_bisections'])
        if actual['ramp'] is not None:
            trial_supports[actual['view_id']] = Q(actual['ramp']['strict_negative_energy_b'])
        old_lo, new_lo = Q(old['new_critical_b_interval'][0]), Q(actual['critical_interval'][0])
        if new_lo > old_lo:
            increased += 1
            positive += old_lo == 0
        dispositions[actual['coexistence_status']] += 1
    grid = []
    for state in states:
        b = Q(state['b'])
        if state['view_id'] in trial_supports and 0 < b <= trial_supports[state['view_id']]:
            assert state['parent_status'] != 'UNIFORM_UNIQUE_GLOBAL_MINIMUM' and not state['coupled_global_gate']
            grid.append(state['case_id'])
    assert grid == report['grid_state_ids_refuted_by_new_ramps']
    counts = {'views': len(source), 'inherited_states': len(states), 'ramp_witnesses': len(trial_supports),
              'improved_critical_lowers': increased, 'zero_lowers_made_positive': positive,
              'states_refuted_by_new_ramps': len(grid), 'dispositions': dict(dispositions)}
    assert counts == report['counts']
    return {**head, 'study_sha256': report_sha, 'counts': counts, 'checked_grid_state_joins': len(states),
            'equal_energy_profiles_computed': False, 'separation_certificates_checked': dispositions[record.COEXISTS]}
