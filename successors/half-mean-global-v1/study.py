"""Apply the variational theorem to every registered source role."""
from collections import Counter
from fractions import Fraction as Q

import record


def classify(w, stiffness):
    lo, hi = map(Q, stiffness)
    record.need(0 < lo <= hi, 'positive ordered stiffness enclosure')
    threshold = 2*(Q(w)-2)
    if lo >= threshold:
        return {'status': record.UNIFORM, 'orientations': 1, 'threshold': threshold,
            'trial_squared_amplitude': None, 'minimum_relative_to_uniform_upper': 0}
    record.need(hi < threshold, 'source stiffness enclosure straddles center threshold')
    gap = threshold-hi
    trial = min(Q(1), gap)/16
    return {'status': record.PAIR, 'orientations': 2, 'threshold': threshold,
        'trial_squared_amplitude': trial, 'minimum_relative_to_uniform_upper': -gap*trial/8}


def curvature(u, w):
    u = Q(u)
    record.need(abs(u) < Q(1, 2), 'open composition domain')
    return 4/(1-4*u*u)-2*Q(w)


def execute(pin, protocol):
    scale, reflection, projection = record.parents()
    jobs = {job['job_id']: job for job in scale['jobs']}
    old_signs = {row['card_id']: row for row in reflection['stationary_cards']}
    period = []
    for old in projection['roles']:
        job = jobs[old['job_id']]
        record.need(old['source_job_sha256'] == record.digest(job) and old['source_b_interval'] == job['b'] and old['w'] == job['w'], 'source period join')
        card_id = job['job_id'].removeprefix('legacy:')
        legacy = old_signs.get(card_id)
        new = classify(job['w'], job['b'])
        record.need(new['status'] == record.PAIR, 'nonzero source fundamental is subcritical')
        period.append({'job_id': job['job_id'], 'role_id': old['role_id'], 'w': job['w'], 'stiffness_interval': job['b'],
            'source_kind': old['source_kind'], 'source_job_sha256': old['source_job_sha256'], 'source_projection_role_sha256': record.digest(old),
            'source_status': old['status'], 'new_global_certificate': old['status'] == record.OPEN_PERIOD,
            'fundamental_to_global_energy_gap': [0, 0], 'retained_projection_deficit_interval': old['projection_deficit_interval'],
            'legacy_numeric_energy_sign': legacy['accepted_numeric_energy_sign'] if legacy else None,
            'legacy_stationary_card_sha256': record.digest(legacy) if legacy else None,
            'energy_sign_relative_to_uniform': 'STRICTLY_NEGATIVE', **new})
    grid = []
    for old in reflection['half_mean_states']:
        state = old['accepted_source_state']
        status = old['new_mean_half_minimizer_class']
        grid.append({'case_id': state['case_id'], 'source_state_index': old['source_state_index'],
            'w': state['w'], 'stiffness': state['b'], 'source_state_sha256': record.digest(state),
            'source_overlay_sha256': record.digest(old), 'source_status': status,
            'new_global_certificate': status == record.OPEN_GRID, **classify(state['w'], [state['b']]*2)})
    counts = {'period_jobs': len(period), 'finite_profiles': sum(r['source_kind']=='finite' for r in period),
        'legacy_period_controls': sum(r['source_kind']=='legacy' for r in period), 'half_mean_grid_roles': len(grid),
        'source_grid_states': len(reflection['source_states']), 'source_grid_views': len(reflection['source_views']),
        'infinite_limits': len(projection['infinite_limits']), 'legacy_no_orbit_cards': len(projection['legacy_no_orbit_cards']),
        'new_period_global_certificates': sum(r['new_global_certificate'] for r in period),
        'new_grid_global_certificates': sum(r['new_global_certificate'] for r in grid),
        'legacy_indeterminate_numeric_signs_resolved_theoretically': sum(r['legacy_numeric_energy_sign']=='INDETERMINATE' for r in period),
        'period_statuses': dict(Counter(r['status'] for r in period)), 'grid_statuses': dict(Counter(r['status'] for r in grid))}
    record.need(all(counts[k] == v for k,v in protocol['cohort'].items()), 'complete source cohort')
    return {**record.header(pin, protocol), 'counts': counts, 'period_roles': period, 'grid_roles': grid,
        'source_grid_states_sha256': record.digest(reflection['source_states']), 'source_grid_views_sha256': record.digest(reflection['source_views']),
        'infinite_limits': projection['infinite_limits'], 'legacy_no_orbit_cards': projection['legacy_no_orbit_cards']}
