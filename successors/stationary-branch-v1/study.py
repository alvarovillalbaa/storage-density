"""Amplitude-parametrized stationary profiles; no physical fitting or dynamics."""
import argparse
from fractions import Fraction as Q
from numeric import integrals, nodes
from record import HERE, VERSION, checked, encoded, load, pack, sha, write


def sign(bounds):
    lo, hi = map(Q, bounds)
    return 'NEGATIVE' if hi < 0 else 'POSITIVE' if lo > 0 else 'INDETERMINATE'


def produce(pin):
    p = checked(pin)
    inputs = load(HERE / 'inputs.json')
    grid = nodes(p['primary']['Darboux_intervals'])
    cards = []
    for w in inputs['interaction_w']:
        for delta in inputs['amplitudes']:
            base = integrals(w, delta, grid, p['primary']['entropy_terms'])
            row = {'id': 'w=' + w + ';delta=' + delta, 'w': w, 'delta': delta, **base, 'replications': []}
            if base['status'] == 'STATIONARY_BRANCH':
                if Q(base['b'][1])-Q(base['b'][0]) > Q(p['primary']['b_width_gate']):
                    raise ValueError('authored arithmetic width gate')
                row.update({'mean_exact': '1/2', 'mu_exact': '0', 'boundary_and_inventory_exact_by_construction': True,
                            'energy_below_uniform_by_branch_theorem': True, 'numeric_energy_sign': sign(base['energy_change']),
                            'fundamental_global_minimum_status': 'NOT_DETERMINED',
                            'profile_knots_are_implicit_quadrature_coordinates': True})
                for n in inputs['replications']:
                    row['replications'].append({'n': n, 'b': [x/(n*n) for x in base['b']],
                        'energy_change': base['energy_change'], 'stationary_by_reflected_concatenation': True,
                        'global_status': 'NOT_DETERMINED' if n == 1 else 'EXCLUDED_BY_STRETCHED_COMPETITOR',
                        'competitor_minus_replica_energy': [-(1-Q(1, n*n))*x for x in reversed(base['gradient'])]})
            cards.append(row)
    branches = [r for r in cards if r['status'] == 'STATIONARY_BRANCH']
    summary = {'amplitude_cards': len(cards), 'stationary_fundamentals': len(branches),
        'no_symmetric_monotone_orbit_cards': len(cards)-len(branches),
        'replication_slots': len(cards)*len(inputs['replications']),
        'stationary_replication_views': sum(len(r['replications']) for r in cards),
        'excluded_global_replication_views': sum(v['n'] > 1 for r in branches for v in r['replications']),
        'numerically_negative_fundamental_energies': sum(r['numeric_energy_sign'] == 'NEGATIVE' for r in branches),
        'numerically_indeterminate_fundamental_energies': sum(r['numeric_energy_sign'] == 'INDETERMINATE' for r in branches),
        'theorem_lower_energy_fundamentals': len(branches)}
    return pack({'version': VERSION, 'freeze_sha256': pin, 'inputs_sha256': sha(HERE / 'inputs.json'),
        'parent_reuse': 'Same exposed interactions, same closed functional; amplitudes determine new b values. Not the parent b grid.',
        'summary': summary, 'cards': cards, 'limits': p['limits']})


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256')
    args = parser.parse_args()
    report = produce(args.freeze_sha256)
    target = HERE / 'results/study.json'
    if args.action == 'capture':
        write(target, report)
    elif not args.study_sha256 or sha(target) != args.study_sha256 or target.read_bytes() != encoded(report):
        raise ValueError('exact study replay')
    print({'status': 'PASS', 'study_sha256': sha(target), 'summary': report['summary']})
