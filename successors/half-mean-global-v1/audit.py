"""Reconstruct every source join and exact energy comparison separately."""
from collections import Counter
from fractions import Fraction as Q

import record


def threshold_fields(interaction, low, high):
    w, blo, bhi = map(Q, [interaction, low, high])
    record.need(0 < blo <= bhi, 'audit stiffness domain')
    margin = 2*w-4-bhi
    threshold = 2*w-4
    if blo+4 >= 2*w:
        return {'status': record.UNIFORM, 'orientations': 1, 'threshold': threshold,
            'trial_squared_amplitude': None, 'minimum_relative_to_uniform_upper': 0}
    record.need(margin > 0, 'audit threshold straddle')
    amplitude2 = Q(1, 16) if margin >= 1 else margin/16
    entropy_tail = 4*amplitude2**2/(3-12*amplitude2)
    upper = -margin*amplitude2/8
    record.need(0 < amplitude2 <= Q(1, 16) and entropy_tail-margin*amplitude2/4 < upper < 0,
        'strict negative trial with full entropy tail')
    return {'status': record.PAIR, 'orientations': 2, 'threshold': threshold,
        'trial_squared_amplitude': amplitude2, 'minimum_relative_to_uniform_upper': upper}


def factored_curvature_difference(midpoint, offset):
    m, x = Q(midpoint), Q(offset)
    record.need(x >= 0 and abs(m)+x < Q(1, 2), 'turning pair domain')
    left, right = m-x, m+x
    denominator = (1-2*left)*(1+2*left)*(1-2*right)*(1+2*right)
    return 64*m*x/denominator


def evaluate(study, pin, study_sha, protocol):
    scale, reflection, projection = record.parents()
    old_period = {r['job_id']: r for r in projection['roles']}
    legacy = {r['card_id']: r for r in reflection['stationary_cards']}
    record.need(len(old_period) == len(projection['roles']) == 67, 'complete unique projection jobs')
    period = []
    for i, job in enumerate(scale['jobs']):
        key = job['job_id']
        old = old_period[key]
        digest = record.digest(job)
        record.need(old['role_id'] == i and old['source_job_sha256'] == digest and old['source_b_interval'] == job['b'], 'period identity')
        kind, label = key.split(':', 1)
        record.need(kind in {'finite', 'legacy'} and old['source_kind'] == kind, 'period family')
        record.need(old['w'] == job['w'] and job['upper_linear_threshold_strict_by_theory'] is True, 'source branch domain')
        fields = threshold_fields(job['w'], *job['b'])
        record.need(fields['status'] == record.PAIR, 'positive nonzero branch')
        card = legacy[label] if kind == 'legacy' else None
        old_status = old['status']
        new = old_status == record.OPEN_PERIOD
        deficit = old['projection_deficit_interval']
        record.need(old_status in {record.OPEN_PERIOD, 'EXACT_GLOBAL_MINIMUM_BY_PARENT'}, 'recognized source status')
        if new:
            record.need(kind == 'finite' and 0 < Q(deficit[0]) <= Q(deficit[1]), 'retained positive projection defect')
        else:
            record.need(list(map(Q, deficit)) == [0, 0], 'zero projection defect of inherited role')
        period.append({'job_id': key, 'role_id': i, 'w': job['w'], 'stiffness_interval': job['b'],
            'source_kind': kind, 'source_job_sha256': digest, 'source_projection_role_sha256': record.digest(old),
            'source_status': old_status, 'new_global_certificate': new, 'fundamental_to_global_energy_gap': [0, 0],
            'retained_projection_deficit_interval': deficit, 'legacy_numeric_energy_sign': card['accepted_numeric_energy_sign'] if card else None,
            'legacy_stationary_card_sha256': record.digest(card) if card else None, 'energy_sign_relative_to_uniform': 'STRICTLY_NEGATIVE', **fields})
    overlays = {r['source_state_index']: r for r in reflection['half_mean_states']}
    grid = []
    for index, state in enumerate(reflection['source_states']):
        if Q(state['mean']) != Q(1, 2):
            record.need(index not in overlays, 'off-half overlay contamination')
            continue
        old = overlays[index]
        record.need(record.encoded(old['accepted_source_state']) == record.encoded(state), 'literal source grid identity')
        fields = threshold_fields(state['w'], state['b'], state['b'])
        status = old['new_mean_half_minimizer_class']
        record.need(status in {record.OPEN_GRID, 'UNIFORM_UNIQUE_GLOBAL_MINIMUM_BY_CENTER_THEOREM',
            'TWO_REFLECTED_GLOBAL_FUNDAMENTALS_IDENTIFIED_IMPLICITLY'}, 'recognized grid status')
        record.need((fields['status'] == record.UNIFORM) == (status == 'UNIFORM_UNIQUE_GLOBAL_MINIMUM_BY_CENTER_THEOREM'), 'source uniform classification agrees')
        grid.append({'case_id': state['case_id'], 'source_state_index': index, 'w': state['w'], 'stiffness': state['b'],
            'source_state_sha256': record.digest(state), 'source_overlay_sha256': record.digest(old), 'source_status': status,
            'new_global_certificate': status == record.OPEN_GRID, **fields})
    record.need(len(grid) == len(overlays) == len(reflection['half_mean_states']), 'complete unique grid overlay')
    inherited = {
        'infinite_limits': scale['finite_roles'],
        'legacy_no_orbit_cards': scale['legacy_roles'],
    }
    for name, rows in inherited.items():
        missing = [r for r in rows if r['job_id'] is None]
        record.need(record.encoded(missing) == record.encoded(projection[name]), f'complete inherited {name}')
    counts = {'period_jobs': len(period), 'finite_profiles': sum(r['source_kind']=='finite' for r in period),
        'legacy_period_controls': sum(r['source_kind']=='legacy' for r in period), 'half_mean_grid_roles': len(grid),
        'source_grid_states': len(reflection['source_states']), 'source_grid_views': len(reflection['source_views']),
        'infinite_limits': len(projection['infinite_limits']), 'legacy_no_orbit_cards': len(projection['legacy_no_orbit_cards']),
        'new_period_global_certificates': sum(r['new_global_certificate'] for r in period),
        'new_grid_global_certificates': sum(r['new_global_certificate'] for r in grid),
        'legacy_indeterminate_numeric_signs_resolved_theoretically': sum(r['legacy_numeric_energy_sign']=='INDETERMINATE' for r in period),
        'period_statuses': dict(Counter(r['status'] for r in period)), 'grid_statuses': dict(Counter(r['status'] for r in grid))}
    record.need(all(counts[k] == v for k,v in protocol['cohort'].items()), 'audit complete cohort')
    expected = {**record.header(pin, protocol), 'counts': counts, 'period_roles': period, 'grid_roles': grid,
        'source_grid_states_sha256': record.digest(reflection['source_states']), 'source_grid_views_sha256': record.digest(reflection['source_views']),
        'infinite_limits': projection['infinite_limits'], 'legacy_no_orbit_cards': projection['legacy_no_orbit_cards']}
    record.need(record.encoded(study) == record.encoded(expected), 'complete typed theorem application')
    return {'status': 'PASS', 'version': record.VERSION, 'study_sha256': study_sha, 'freeze_sha256': pin, 'counts': counts,
        'period_joins_rebuilt': 67, 'grid_joins_rebuilt': 70, 'strict_rational_trial_bounds_checked': len(period)+sum(r['status']==record.PAIR for r in grid),
        'old_numeric_intervals_reintegrated': False, 'primary_study_imported': False,
        'shared': 'Written variational proof, accepted period enclosures, rational arithmetic and source record primitives.',
        'formal_proof_assistant': False, 'physical_validation': False}
