"""All-rate dual repair for every retained proposal in the five open rests."""
import argparse
from fractions import Fraction as F
import time
import record

def execute(p):
    began = time.monotonic()
    parent = record.parent()
    _, runs = record.common.source()
    old = record.common.numerical()
    open_cases = [c for c in parent['cases'] if c['status'] == 'UNRESOLVED_REALIZATION']
    assert [c['run_id'] for c in open_cases] == p['run_ids']
    cases = []
    for case in open_cases:
        run = runs[case['run_id']]
        times = run['times']
        alpha = [(t-times[0])/(times[-1]-times[0]) for t in times]
        y = [-case['orientation']*v for v in run['voltages']]
        proofs = []
        for r in case['rounds']:
            proposal = record.load(record.PARENT/r['proposal_binding']['path'])
            q = [[i, F(w)] for i, w in proposal['raw_signed_weights']]
            assert sum(w for i, w in q) == 0 and sum(abs(w) for i, w in q) <= 1
            cover = old.inherited.kernel.cover(q, alpha, p)
            weights = old.inherited.kernel.repair(q, cover['B_upper'], len(y))
            proofs.append({'round': r['round'], 'proposal_binding': r['proposal_binding'], 'cover': cover,
                           'repaired_weights': weights, 'all_rate_error_lower_V': sum(w*y[i] for i, w in weights)})
        best = max(range(len(proofs)), key=lambda i: proofs[i]['all_rate_error_lower_V'])
        lower = max(F(case['parent_shape_lower_V']), proofs[best]['all_rate_error_lower_V'])
        upper = F(case['uniform_error_upper_V'])
        assert lower <= upper
        cases.append({'run_id': case['run_id'], 'orientation': case['orientation'], 'proofs': proofs, 'selected_proof_round': best+1,
                      'uniform_error_bounds_V': [lower, upper], 'status': 'REFUTED_ALL_POSITIVE_RATES' if lower > F(p['target_budget_V']) else 'UNRESOLVED_REALIZATION'})
        assert time.monotonic()-began < p['phase_wall_seconds']
    return {'status': 'PASS', 'version': record.VERSION, 'parent_pins': record.PINS, 'cases': cases,
            'counts': {'open_runs': 5, 'captured_dual_seeds': sum(len(c['proofs']) for c in cases),
                       'all_rate_cells': sum(q['cover']['leaves'] for c in cases for q in c['proofs']),
                       'all_rate_refuted_runs': sum(c['status'] == 'REFUTED_ALL_POSITIVE_RATES' for c in cases),
                       'unresolved_runs': sum(c['status'] == 'UNRESOLVED_REALIZATION' for c in cases)}, 'limits': p['limits']}

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    result = execute(p)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.study_sha256 and record.load(path) == record.pack(result)
    print(record.encoded({'status': 'PASS', 'counts': result['counts'], 'study_sha256': record.sha(path)}).decode(), end='')
