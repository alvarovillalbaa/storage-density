"""Independent source and all-rate dual audit;no primary cover or LP import."""
import argparse
from fractions import Fraction as F
import time
import record

def verify(d, p):
    began = time.monotonic()
    assert d['status'] == 'PASS' and d['version'] == record.VERSION and d['parent_pins'] == record.PINS and d['limits'] == p['limits']
    parent = record.parent()
    _, runs = record.common.source(secondary=True)
    old_audit = record.common.numerical(secondary=True)
    rows = {}
    raw = record.common.tape(record.PARENT/'results/predictions.csv.gz')
    for line in raw.decode().splitlines()[1:]:
        run, sign, round_no, index, lo, hi = map(int, line.split(','))
        if run in p['run_ids']:
            rows.setdefault((run, sign, round_no), []).append([lo, hi])
    old_cases = [c for c in parent['cases'] if c['status'] == 'UNRESOLVED_REALIZATION']
    assert len(d['cases']) == len(old_cases) == 5 and [c['run_id'] for c in old_cases] == p['run_ids']
    cells = points = refuted = 0
    for case, previous in zip(d['cases'], old_cases, strict=True):
        assert (case['run_id'], case['orientation']) == (previous['run_id'], previous['orientation'])
        run = runs[case['run_id']]
        times = run['times']
        alpha = [(t-times[0])/(times[-1]-times[0]) for t in times]
        y = [-case['orientation']*v for v in run['voltages']]
        assert len(case['proofs']) == len(previous['rounds']) == 3
        lowers = []
        for q, r in zip(case['proofs'], previous['rounds'], strict=True):
            assert q['round'] == r['round'] and q['proposal_binding'] == r['proposal_binding']
            proposal = record.load(record.PARENT/r['proposal_binding']['path'])
            primal = {**r['primal'], 'prediction_enclosures': rows[(case['run_id'], case['orientation'], r['round'])]}
            certificate = {k: q[k] for k in ['cover', 'repaired_weights', 'all_rate_error_lower_V']}
            upper, lower = old_audit.certificate({**certificate, 'primal': primal}, proposal, alpha, y, p)
            assert upper == F(r['primal']['full_point_error_upper_V'])
            lowers.append(lower)
            cells += q['cover']['leaves']
            points += len(y)
        best = max(range(len(lowers)), key=lambda i: lowers[i])
        lower = max(F(previous['parent_shape_lower_V']), lowers[best])
        upper = F(previous['uniform_error_upper_V'])
        assert lower <= upper and case['selected_proof_round'] == best+1 and case['uniform_error_bounds_V'] == list(map(str, [lower, upper]))
        status = 'REFUTED_ALL_POSITIVE_RATES' if lower > F(p['target_budget_V']) else 'UNRESOLVED_REALIZATION'
        assert case['status'] == status
        refuted += status == 'REFUTED_ALL_POSITIVE_RATES'
        assert time.monotonic()-began < p['phase_wall_seconds']
    counts = {'open_runs': 5, 'captured_dual_seeds': 15, 'all_rate_cells': cells, 'all_rate_refuted_runs': refuted, 'unresolved_runs': 5-refuted}
    assert d['counts'] == counts
    return {'status': 'PASS', 'version': record.VERSION, 'study_sha256': record.digest(d), 'counts': counts,
            'parent_prediction_checks': points, 'every_all_rate_cell_and_repaired_objective_checked': True,
            'primary_cover_or_tableau_imported': False, 'physical_validation': False}

if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    assert record.sha(record.HERE/'results/study.json') == args.study_sha256
    result = verify(record.load(record.HERE/'results/study.json'), p)
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == args.audit_sha256 and record.load(path) == result
    print(record.encoded(result).decode(), end='')
