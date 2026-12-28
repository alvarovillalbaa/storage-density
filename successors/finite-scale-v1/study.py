"""All new finite spatial scales and the complete legacy branch comparison."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record


def job(job_id, w, delta, source, p):
    assert 0 < delta[0] <= delta[1] < Q(1, 2)
    constants, leaves, J = kernel.integrate(w, delta, p)
    scale = kernel.scale(w, J)
    assert (scale['b'][1]-scale['b'][0])/scale['b'][0] <= Q(p['maximum_stiffness_relative_enclosure'])
    return {'job_id': job_id, 'w': str(w), 'delta': delta, 'source_sha256': record.digest(source),
        'constants': constants, 'leaves': len(leaves), 'upper_linear_threshold_strict_by_theory': True,
        **scale}, {'job_id': job_id, 'leaves': leaves}


def run(pin, mode):
    p = record.checked(pin)
    parent, branch, reflection, states = record.source()
    jobs, tapes, finite, old = [], [], [], []
    for source in parent['roles']:
        base = {'role_id': source['role_id'], 'source_sha256': record.digest(source), 'w': source['w'], 'q': source['q'], 'rho': source['rho']}
        if source['endpoint'] is None:
            finite.append({**base, 'status': 'INFINITE_LIMIT_NO_FINITE_PERIOD', 'job_id': None,
                'b_limit': '0', 'epsilon_limit': '0', 'unit_domain_width_limit': '0', 'quantile_position_limits': ['1/2', '1/2'],
                'finite_positive_b_profile_claimed': False})
            continue
        delta = tuple(map(Q, source['endpoint']['amplitude_interval']))
        row, tape = job('finite:'+source['role_id'], Q(source['w']), delta, source, p)
        jobs.append(row)
        tapes.append(tape)
        finite.append({**base, 'status': 'FINITE_SPATIAL_SCALE_ENCLOSED', 'job_id': row['job_id'], **kernel.finite_width(source, row, p)})
        print(json.dumps({'period_jobs_complete': len(jobs), 'cells_in_current_job': row['leaves']}), flush=True)
    for card in branch['cards']:
        base = {'card_id': card['id'], 'source_sha256': record.digest(card), 'source_status': card['status']}
        if not card['replications']:
            old.append({**base, 'status': 'NO_SOURCE_SYMMETRIC_ORBIT', 'job_id': None})
            continue
        delta = Q(card['delta'])
        row, tape = job('legacy:'+card['id'], Q(card['w']), (delta, delta), card, p)
        jobs.append(row)
        tapes.append(tape)
        newJ, oldJ = row['J'], tuple(map(Q, card['J']))
        newb, oldb = row['b'], tuple(map(Q, card['b']))
        assert max(newJ[0], oldJ[0]) <= min(newJ[1], oldJ[1]) and max(newb[0], oldb[0]) <= min(newb[1], oldb[1])
        old.append({**base, 'status': 'LEGACY_PERIOD_REENCLOSED', 'job_id': row['job_id'],
            'old_J': card['J'], 'old_b': card['b'], 'J_overlap': True, 'b_overlap': True,
            'new_J_strictly_narrower': newJ[1]-newJ[0] < oldJ[1]-oldJ[0], 'old_classification_rewritten': False})
        print(json.dumps({'period_jobs_complete': len(jobs), 'cells_in_current_job': row['leaves']}), flush=True)
    count = sum(len(t['leaves']) for t in tapes)
    assert len(jobs) == 67 and count <= p['maximum_total_cells']
    counts = {'period_jobs': len(jobs), 'finite_source_roles': len(finite), 'finite_scales': 48, 'infinite_limit_roles': 12,
        'legacy_cards': len(old), 'legacy_period_controls': 19, 'legacy_no_orbit_roles': 23, 'quadrature_cells': count,
        'finite_global_statuses': dict(Counter(j['global_status'] for j in jobs[:48])),
        'legacy_global_statuses': dict(Counter(j['global_status'] for j in jobs[48:])),
        'legacy_narrower_J_intervals': sum(v.get('new_J_strictly_narrower', False) for v in old),
        'source_old_quantile_roles_preserved': len(parent['old_quantile_roles']), 'source_views': len(states['views']), 'source_state_labels': len(states['source_states'])}
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS, 'counts': counts,
        'jobs': jobs, 'finite_roles': finite, 'legacy_roles': old, 'tape': record.tape({'jobs': tapes}, mode),
        'source_branch_cards_sha256': record.digest(branch['cards']), 'source_reflection_sha256': record.digest(reflection),
        'source_views_sha256': record.digest(states['views']), 'source_states_sha256': record.digest(states['source_states']),
        'units': p['units'], 'limits': p['limits'], 'physical_length_identified': False, 'physical_validation': False,
        'new_measurements': 0, 'native_admission': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256, args.mode)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.study_sha256 and path.read_bytes() == record.encoded(result)
    print(json.dumps({'status': 'PASS', 'counts': result['counts'], 'study_sha256': record.sha(path)}))
