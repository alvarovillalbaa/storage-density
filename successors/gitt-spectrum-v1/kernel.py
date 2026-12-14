"""Complete-source finite-spectrum witnesses from captured floating proposals."""
from fractions import Fraction as F
import record

def initialize(p, n):
    old = record.numerical()
    config = {**p, 'discovery': dict(p['discovery'])}
    candidates = set(config['discovery']['initial_source_indices'])
    config['discovery']['initial_source_indices'] = sorted({i for i in candidates if i < n} | {j*(n-1)//8 for j in range(9)} | {n-1})
    return old, config, old.initial_rates(p)

def refine(rates):
    finite = sorted(F(x) for x in rates if x is not None)
    return sorted(set(finite) | {(a+b)/2 for a, b in zip(finite, finite[1:])})+[None]

def certify(old, proposal, alpha, y):
    result = old.primal(proposal, alpha, y)
    assert all(F(m['finite_x']) > 0 and F(m['mass_V']) > 0 for m in result['finite_modes'])
    return result

def run_case(run, orientation, p, capture, parent_lower):
    times = run['times']
    alpha = [(t-times[0])/(times[-1]-times[0]) for t in times]
    y = [-orientation*v for v in run['voltages']]
    old, config, rates = initialize(p, len(y))
    rounds = []
    for j in range(p['discovery']['maximum_rounds']):
        proposal, binding = capture(j+1, lambda: old.discover(alpha, y, rates, config))
        assert proposal['rates_x'] == record.pack(rates)
        primal = certify(old, proposal, alpha, y)
        rounds.append({'round': j+1, 'proposal_binding': binding, 'primal': primal})
        assert F(primal['full_point_error_upper_V']) >= parent_lower
        if F(primal['full_point_error_upper_V']) <= F(p['target_budget_V']):
            break
        rates = refine(rates)
    best = min(range(len(rounds)), key=lambda i: F(rounds[i]['primal']['full_point_error_upper_V']))
    upper = F(rounds[best]['primal']['full_point_error_upper_V'])
    return {'run_id': run['run_id'], 'orientation': orientation, 'source_points': len(y),
            'normalized_times_sha256': record.digest(alpha), 'parent_shape_lower_V': parent_lower,
            'uniform_error_upper_V': upper, 'selected_round': best+1,
            'status': 'FINITE_POSITIVE_SPECTRUM_WITNESS' if upper <= F(p['target_budget_V']) else 'UNRESOLVED_REALIZATION',
            'rounds': rounds}
