"""Full-report independent checker; strict structure before finer calculations."""
import argparse
from decimal import localcontext
from fractions import Fraction as Q
from independent import calculate, prepare
from record import HERE, VERSION, checked, encoded, load, sha, write


def bounds(x):
    if not isinstance(x, list) or len(x) != 2 or not all(isinstance(v, str) for v in x):
        raise ValueError('exact interval encoding')
    lo, hi = map(Q, x)
    if lo > hi:
        raise ValueError('inverted interval')
    return lo, hi


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(report, pin, study_pin, numeric=True):
    p = checked(pin)
    inp = load(HERE / 'inputs.json')
    require(set(report) == {'version', 'freeze_sha256', 'inputs_sha256', 'parent_reuse', 'summary', 'cards', 'limits'}, 'report keys')
    require(report['version'] == VERSION and report['freeze_sha256'] == pin and report['inputs_sha256'] == sha(HERE / 'inputs.json'), 'report pins')
    require(report['limits'] == p['limits'], 'physical evidence promotion')
    require(report['parent_reuse'] == 'Same exposed interactions, same closed functional; amplitudes determine new b values. Not the parent b grid.', 'reuse scope')
    expected = [(w, d) for w in inp['interaction_w'] for d in inp['amplitudes']]
    require(len(report['cards']) == len(expected), 'complete denominator')
    branches = []
    base_keys = {'id', 'w', 'delta', 'status', 'endpoint', 'replications'}
    extra = {'J', 'K', 'b', 'gradient', 'energy_change', 'right_half_knots', 'mean_exact', 'mu_exact',
             'boundary_and_inventory_exact_by_construction', 'energy_below_uniform_by_branch_theorem',
             'numeric_energy_sign', 'fundamental_global_minimum_status', 'profile_knots_are_implicit_quadrature_coordinates'}
    with localcontext() as ctx:
        ctx.prec = 100
        from independent import value
        for r, (w, delta) in zip(report['cards'], expected, strict=True):
            require((r['id'], r['w'], r['delta']) == ('w='+w+';delta='+delta, w, delta), 'card identity/order')
            d = value(delta)
            endpoint = value(w)-((1+2*d)/(1-2*d)).ln()/(2*d)
            el, eh = bounds(r['endpoint'])
            require(value(el) <= endpoint <= value(eh), 'endpoint enclosure')
            eligible = endpoint > 0
            require(r['status'] == ('STATIONARY_BRANCH' if eligible else 'NO_SYMMETRIC_MONOTONE_ORBIT'), 'orbit classification')
            require(set(r) == (base_keys | extra if eligible else base_keys), 'card keys')
            if not eligible:
                require(not r['replications'], 'refused orbit retained without fabricated numbers')
                continue
            branches.append(r)
            require(r['mean_exact'] == '1/2' and r['mu_exact'] == '0' and
                    r['boundary_and_inventory_exact_by_construction'] is True and r['energy_below_uniform_by_branch_theorem'] is True and
                    r['profile_knots_are_implicit_quadrature_coordinates'] is True and
                    r['fundamental_global_minimum_status'] == 'NOT_DETERMINED', 'stationarity/global distinction')
            for k in ['J', 'K', 'b', 'gradient']:
                require(bounds(r[k])[0] > 0, 'strictly positive '+k)
            bl, bh = bounds(r['b'])
            require(bh-bl <= Q(p['primary']['b_width_gate']) and bh < 2*Q(w)-4, 'period width/critical bound')
            lo, hi = bounds(r['energy_change'])
            require(r['numeric_energy_sign'] == ('NEGATIVE' if hi < 0 else 'POSITIVE' if lo > 0 else 'INDETERMINATE'), 'numerical sign')
            require(len(r['right_half_knots']) == 5, 'knots denominator')
            for knot, angle in zip(r['right_half_knots'], inp['quarter_angle_fractions'], strict=True):
                require(set(knot) == {'angle_fraction', 's', 'c'} and Q(knot['angle_fraction']) == Q(angle), 'knot identity')
                sl, sh = bounds(knot['s']); cl, ch = bounds(knot['c'])
                require(Q(1, 2) <= sl <= sh <= 1 and Q(1, 2) <= cl <= ch < 1, 'knot domain')
            require(len(r['replications']) == len(inp['replications']), 'replication denominator')
            for v, n in zip(r['replications'], inp['replications'], strict=True):
                require(set(v) == {'n', 'b', 'energy_change', 'stationary_by_reflected_concatenation', 'global_status', 'competitor_minus_replica_energy'}, 'replication keys')
                require(type(v['n']) is int and v['n'] == n and v['stationary_by_reflected_concatenation'] is True, 'replication identity')
                require(bounds(v['b']) == tuple(x/(n*n) for x in bounds(r['b'])) and v['energy_change'] == r['energy_change'], 'replica scaling')
                require(v['global_status'] == ('NOT_DETERMINED' if n == 1 else 'EXCLUDED_BY_STRETCHED_COMPETITOR'), 'global competitor classification')
                require(bounds(v['competitor_minus_replica_energy']) == tuple(-(1-Q(1, n*n))*x for x in reversed(bounds(r['gradient']))), 'constructive energy decrement')
        summary = {'amplitude_cards': len(expected), 'stationary_fundamentals': len(branches),
            'no_symmetric_monotone_orbit_cards': len(expected)-len(branches), 'replication_slots': len(expected)*3,
            'stationary_replication_views': len(branches)*3, 'excluded_global_replication_views': len(branches)*2,
            'numerically_negative_fundamental_energies': sum(r['numeric_energy_sign'] == 'NEGATIVE' for r in branches),
            'numerically_indeterminate_fundamental_energies': sum(r['numeric_energy_sign'] == 'INDETERMINATE' for r in branches),
            'theorem_lower_energy_fundamentals': len(branches)}
        require(report['summary'] == summary, 'complete summary')
    nested = 0
    if numeric:
        grid = prepare(p['audit']['Darboux_intervals'])
        for r in report['cards']:
            result = calculate(r['w'], r['delta'], grid)
            require(result['status'] == r['status'], 'independent orbit')
            if result['status'] != 'STATIONARY_BRANCH':
                continue
            with localcontext() as ctx:
                ctx.prec = 100
                for key in ['J', 'K', 'b', 'gradient', 'energy_change']:
                    a, b = bounds(r[key]); lo, hi = result[key]
                    require(value(a) <= lo <= hi <= value(b), 'finer enclosure nested: '+r['id']+' '+key)
                    nested += 1
                for k, other in zip(r['right_half_knots'], result['knots'], strict=True):
                    for key in ['s', 'c']:
                        a, b = bounds(k[key]); lo, hi = other[key]
                        if a == b:
                            require(lo-value('1e-49') <= value(a) <= hi+value('1e-49'), 'exact endpoint')
                        else:
                            require(value(a) <= lo <= hi <= value(b), 'finer knot enclosure')
                        nested += 1
    return {'version': VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': study_pin,
        'summary': summary, 'finer_nested_intervals': nested, 'separate_log_potential_finer_grid': numeric,
        'formal_proof_checker': False, 'independent_empirical_evidence': False, 'limits': p['limits']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['capture', 'replay'])
    parser.add_argument('--freeze-sha256', required=True)
    parser.add_argument('--study-sha256', required=True)
    parser.add_argument('--audit-sha256')
    parser.add_argument('--candidate')
    args = parser.parse_args()
    path = HERE / 'results/study.json'
    require(sha(path) == args.study_sha256, 'external study pin')
    report = load(args.candidate or path)
    try:
        audit = verify(report, args.freeze_sha256, args.study_sha256)
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        print(encoded({'status': 'REFUSED', 'errors': [str(exc)]}).decode(), end='')
        raise SystemExit(2)
    target = HERE / 'results/audit.json'
    if args.candidate:
        raise ValueError('candidate unexpectedly admitted')
    if args.action == 'capture':
        write(target, audit)
    else:
        require(args.audit_sha256 and sha(target) == args.audit_sha256 and target.read_bytes() == encoded(audit), 'exact independent replay')
    print({'status': 'PASS', 'audit_sha256': sha(target), 'finer_nested_intervals': audit['finer_nested_intervals']})
