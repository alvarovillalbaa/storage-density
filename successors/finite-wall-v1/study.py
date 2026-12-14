"""Complete fixed depth-fraction matrix and all unchanged source-card overlays."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import kernel
import record


def run(pin):
    p = record.checked(pin)
    profiles, nodes, wall, branch, reflection, states = record.source()
    refined = [kernel.refine(profile) for profile in profiles]
    profiles, refinement_certificates = [v[0] for v in refined], [v[1] for v in refined]
    by_w = {x['w']: x for x in profiles}
    wall_widths = {(x['profile_id'], Q(x['q'])): x for x in wall['widths']}
    roles = [kernel.role(profile, nodes[profile['w']], wall_widths[profile['w'], q], q, rho, p)
             for profile in profiles for q in map(Q, p['quantiles']) for rho in map(Q, p['depth_fractions'])]
    joins = [kernel.join(card, by_w.get(card['w']), nodes.get(card['w']), q, p)
             for card in branch['cards'] for q in map(Q, p['quantiles'])]
    counts = {'potentials': len(profiles), 'width_roles': len(roles), 'finite_stationary_profiles': sum(x['endpoint'] is not None for x in roles),
              'infinite_wall_limit_roles': sum(x['endpoint'] is None for x in roles), 'source_integrand_nodes': 8196,
              'quadrature_cells': sum(x['quadrature_cells'] for x in roles), 'old_branch_cards': len(branch['cards']),
              'old_replication_slots': 126, 'old_quantile_roles': len(joins), 'old_quantile_statuses': dict(Counter(x['status'] for x in joins)),
              'numeric_strict_inflations': sum(x['numeric_strict_inflation'] for x in roles), 'source_views': len(states['views']),
              'old_state_labels': len(states['source_states']), 'bulk_root_refinements': len(refinement_certificates)}
    assert (len(roles), len(joins), counts['finite_stationary_profiles'], counts['quadrature_cells']) == (60, 126, 48, 43520)
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS, 'counts': counts,
            'refinements': refinement_certificates, 'roles': roles, 'old_quantile_roles': joins, 'source_views_sha256': record.digest(states['views']),
            'source_states_sha256': record.digest(states['source_states']), 'old_stationary_cards_sha256': record.digest(branch['cards']),
            'old_reflection_result_sha256': record.digest(reflection), 'old_wall_result_sha256': record.digest(wall),
            'units': p['units'], 'limits': p['limits'], 'new_period_or_stiffness_computation': False,
            'all_positive_stiffness_global_minimum_claimed': False, 'physical_validation': False, 'new_measurements': 0,
            'native_admission': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    if args.mode == 'capture':
        record.write(record.HERE/'results/first-study-attempt.json', {'freeze_sha256': args.freeze_sha256, 'preserve_on_failure': True})
    result = run(args.freeze_sha256)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.study_sha256 and path.read_bytes() == record.encoded(result)
    print(json.dumps({'status': 'PASS', 'counts': result['counts'], 'study_sha256': record.sha(path)}))
