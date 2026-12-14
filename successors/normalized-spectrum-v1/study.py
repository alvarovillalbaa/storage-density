"""Bounded discovery and exact certificate replay for every old open1mVrole."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
import time
import inherited
import kernel
import record


def execute(p, captured=None):
    began = time.monotonic()
    budget = F(p['budget_V'])
    traces = inherited.primary()
    parent = inherited.parent()
    proposals = {r['trace_id']: r for r in captured['cases']} if captured else None
    cases = []
    for trace in traces:
        old = parent[trace['id']]
        lo, hi = map(F, old['minimum_uniform_error_bounds_V'])
        parent_open = lo <= budget < hi
        sign = 1 if trace['conditioning'] == 'charge' else -1
        times = trace['times']
        alpha = [(t - times[0]) / (times[-1] - times[0]) for t in times]
        y = [sign * v for v in trace['voltages']]
        boundary = kernel.strict_boundary(y, budget)
        rounds = []
        if lo > budget:
            status = 'REFUTED_ALL_POSITIVE_RATES'
        elif hi <= budget:
            status = 'FINITE_POSITIVE_SPECTRUM_WITNESS'
        elif boundary['nonattainment_exclusion']:
            status = 'BOUNDARY_NONATTAINMENT_EXCLUSION'
        else:
            status, rates = 'UNRESOLVED_REALIZATION', kernel.initial_rates(p)
            for j in range(p['discovery']['maximum_rounds_per_open_role']):
                if proposals is None:
                    proposal = kernel.discover(alpha, y, rates, p)
                else:
                    proposal = proposals[trace['id']]['rounds'][j]['proposal']
                    assert proposal['rates_x'] == record.pack(rates), 'captured discovery rate identity'
                certificate = kernel.certify(proposal, alpha, y, p)
                rounds.append({'round': j + 1, 'proposal': proposal, 'certificate': certificate})
                lo = max(lo, certificate['all_rate_error_lower_V'])
                hi = min(hi, certificate['primal']['full_point_error_upper_V'])
                assert lo <= hi, 'all-rate primal/dual contradiction'
                if lo > budget:
                    status = 'REFUTED_ALL_POSITIVE_RATES'
                    break
                if hi <= budget:
                    status = 'FINITE_POSITIVE_SPECTRUM_WITNESS'
                    break
                enriched = kernel.enrich(rates, certificate)
                if enriched == rates:
                    break
                rates = enriched
        cases.append({'trace_id': trace['id'], 'canonical_time_voltage_sha256': trace['canonical_time_voltage_sha256'],
            'orientation': sign, 'source_points': len(y), 'normalized_times_sha256': record.digest(alpha),
            'parent_bounds_V': old['minimum_uniform_error_bounds_V'], 'targeted_parent_open': parent_open,
            'strict_boundary': boundary, 'rounds': rounds, 'uniform_error_bounds_V': [lo, hi], 'status': status,
            'parent_certificates_reused': True, 'newly_resolved_parent_open': parent_open and status != 'UNRESOLVED_REALIZATION'})
        print(json.dumps({'trace': trace['id'], 'targeted_parent_open': parent_open, 'rounds': len(rounds), 'status': status}), flush=True)
        if time.monotonic() - began > p['phase_wall_seconds']:
            raise ValueError('phase wall budget')
    rounds = [q for r in cases for q in r['rounds']]
    counts = {'source_traces': len(traces), 'source_points': sum(len(t['times']) for t in traces), 'roles': len(cases),
        'parent_open_roles': sum(r['targeted_parent_open'] for r in cases), 'parent_closed_roles_reused': sum(not r['targeted_parent_open'] for r in cases),
        'numerical_search_roles': sum(bool(r['rounds']) for r in cases), 'discovery_rounds': len(rounds),
        'full_point_primal_checks': sum(q['certificate']['primal']['source_points_checked'] for q in rounds),
        'continuous_rate_cells': sum(q['certificate']['cover']['leaves'] for q in rounds),
        'finite_mode_roles': sum(len(q['certificate']['primal']['finite_modes']) for q in rounds),
        'newly_resolved_parent_open': sum(r['newly_resolved_parent_open'] for r in cases),
        'statuses': dict(Counter(r['status'] for r in cases))}
    assert counts['source_traces'] == 18 and counts['source_points'] == 25938 and counts['parent_open_roles'] == 10
    return {'status': 'PASS', 'version': record.VERSION, 'cases': cases, 'counts': counts,
        'parent_report_sha256': record.sha(record.OWNER / 'successors/continuum-dual-v1/results/study.json'),
        'limits': p['limits'], 'floating_discovery_replayed': False, 'global_minimax_optimum_claimed': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    path = record.HERE / 'results/study.json'
    if a.mode == 'capture':
        record.write(record.HERE / 'results/first-attempt.json', {'freeze_sha256': a.freeze_sha256, 'preserve_on_failure': True})
        d = execute(p)
        record.write(path, d)
    else:
        assert record.sha(path) == a.study_sha256
        d = execute(p, record.load(path))
        assert path.read_bytes() == record.encoded(d), 'exact primary certificate replay'
    print(json.dumps({'status': 'PASS', 'study_sha256': record.sha(path), 'counts': d['counts']}))
