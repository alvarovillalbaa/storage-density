"""Construct rational ramp and strict-criticality certificates."""
from collections import Counter
from fractions import Fraction as Q

import record


def ramp(w, r, entropy_gate_lo):
    slope = (1-2*r) * entropy_gate_lo / 2
    assert w > 2 and 0 < r < Q(1, 2) and slope > 0
    step = min(r/2, slope*r/8)
    lo, hi = r-step, 1-r
    gap = hi-lo
    weight = (hi-r)/gap
    saving = weight * step * slope / 2
    chord_gap = (w-2)*gap**2/6
    width = min(weight, 1-weight, saving/(2*chord_gap))
    return {'composition_interval_at_lower_mean': [lo, hi], 'slope_lower': slope,
            'plateau_lengths': [weight-width/2, 1-weight-width/2], 'ramp_width': width,
            'bulk_saving_lower': saving, 'chord_gap_upper': chord_gap,
            'strict_negative_energy_b': 9*saving*width/gap**2}


def separation(w, r, b, steps):
    coefficient = 2*w-b
    lo, hi = r, Q(1, 2)
    shortfall = 1-coefficient*r*(1-r)
    assert coefficient > 4 and shortfall > 0
    for _ in range(steps):
        mid = (lo+hi)/2
        if coefficient*mid*(1-mid) <= 1:
            lo = mid
        else:
            hi = mid
    d = max(lo-r, shortfall/coefficient)
    assert d > 0
    return {'active_at_or_above_b': b, 'peak_at_lower_mean_exceeds_root_in': [lo, hi],
            'excursion_toward_half_strict_lower': d, 'composition_variance_strict_lower': 3*b*d**2/(20*(w-2))}


def classify(view, steps):
    w, mean = Q(view['w']), Q(view['mean'])
    local = max(Q(0), 2*w-1/(mean*(1-mean)))
    old_lo, hi = map(Q, view['new_critical_b_interval'])
    status = view['all_field_critical_status']
    result = {'view_id': view['view_id'], 'w': w, 'mean': mean, 'local_positive_boundary': local,
              'parent_critical_interval': [old_lo, hi], 'critical_interval': [old_lo, hi],
              'coexistence_status': 'NO_POSITIVE_CRITICAL_POINT' if status == record.ZERO else 'MEAN_HALF_UNIFORM_UNIQUE_AT_CRITICAL',
              'ramp': None, 'separation': None}
    if status == record.OPEN:
        r = min(mean, 1-mean)
        trial = ramp(w, r, Q(view['parent_sufficient_boundary'][0]))
        lo = max(old_lo, local, trial['strict_negative_energy_b'])
        assert 0 < lo < hi < 2*w-4
        result.update(ramp=trial, critical_interval=[lo, hi], coexistence_status=record.UNRESOLVED)
        if lo > local:
            result.update(coexistence_status=record.COEXISTS, separation=separation(w, r, lo, steps))
    return result


def execute(pin, p):
    views, states = record.sources(p)
    rows = [classify(view, p['root_bisections']) for view in views]
    ramps = {v['view_id']: v['ramp']['strict_negative_energy_b'] for v in rows if v['ramp']}
    grid = [s['case_id'] for s in states if 0 < Q(s['b']) <= ramps.get(s['view_id'], 0)]
    counts = {'views': len(rows), 'inherited_states': len(states), 'ramp_witnesses': len(ramps),
              'improved_critical_lowers': sum(v['critical_interval'][0] > v['parent_critical_interval'][0] for v in rows),
              'zero_lowers_made_positive': sum(v['critical_interval'][0] > 0 == v['parent_critical_interval'][0] for v in rows),
              'states_refuted_by_new_ramps': len(grid),
              'dispositions': dict(Counter(v['coexistence_status'] for v in rows))}
    return {**record.header(pin, p), 'counts': counts, 'views': rows, 'inherited_states': states,
            'grid_state_ids_refuted_by_new_ramps': grid}
