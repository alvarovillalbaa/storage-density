"""Independent half-plane intersection audit; imports no primary science driver."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import gzip
import hashlib
from itertools import combinations
import time
import record


def in_cone(y):
    a, b, c = [y[j] - y[j + 1] for j in range(3)]
    return min(a, b, c) >= 0 and b >= c and a * c - b * b >= 0


def allowed(point, lines):
    return all(a * point[0] + b * point[1] <= c for a, b, c in lines)


def vertices(lines):
    points = set()
    for (a, b, c), (d, e, f) in combinations(lines, 2):
        determinant = a * e - b * d
        if determinant:
            point = (Q(c * e - b * f, determinant), Q(a * f - c * d, determinant))
            if allowed(point, lines):
                points.add(point)
    return sorted(points)


def decide(y, e):
    if len(y) != 4 or e < 0:
        raise ValueError('four values/nonnegative budget')
    if in_cone(y):
        return True
    if e == 0:
        return False
    if max(v - e for v in y) <= min(v + e for v in y):
        return True
    a, b, c = [y[j] - y[j + 1] for j in range(3)]
    if min(a + 2 * e, b + 2 * e, c + 2 * e, a - b + 4 * e, b - c + 4 * e) < 0:
        return False
    parameters = [(0, 1), (1, 1)]
    denom, numer = a + b, b + c
    if denom and 0 <= Q(numer, denom) <= 1:
        parameters.append((numer, denom))
    for n, d in parameters:
        if a * n ** 2 - 2 * b * n * d + c * d ** 2 < -2 * e * (n + d) ** 2:
            return False
    A, D, E = y[0] + e, y[3] - e, y[3] + e
    for u in [y[1] - e, y[1], y[1] + e]:
        for v in [y[2] - e, y[2], y[2] + e]:
            z = [A, u, v, max(D, 2 * v - u)]
            if all(y[j] - e <= z[j] <= y[j] + e for j in range(4)) and in_cone(z):
                return True
    base = [(1, 0, y[1] + e), (-1, 0, e - y[1]), (0, 1, y[2] + e), (0, -1, e - y[2]), (1, 0, A), (-1, 1, 0)]
    second = base + [(1, -2, -D), (-1, 2, E), (2, -1, A)]
    if vertices(second):
        return True
    first = base + [(0, -1, -D), (-1, 2, D)]
    pts = vertices(first)
    candidates = list(pts)
    # Enumerating every vertex chord includes every boundary edge. Additional
    # chord points stay inside the convex polygon and cannot create false maxima.
    for p, q in combinations(pts, 2):
        du, dv = q[0] - p[0], q[1] - p[1]
        f0 = (A - p[0]) * (p[1] - D) - (p[0] - p[1]) ** 2
        f1 = (A - q[0]) * (q[1] - D) - (q[0] - q[1]) ** 2
        bend = du ** 2 - du * dv + dv ** 2
        if bend:
            t = Q(f1 - f0 + bend, 2 * bend)
            if 0 <= t <= 1:
                candidates.append((p[0] + t * du, p[1] + t * dv))
    stationary = (Q(A + 2 * D, 3), Q(2 * A + D, 3))
    if allowed(stationary, first):
        candidates.append(stationary)
    return any((A - u) * (v - D) >= (u - v) ** 2 for u, v in candidates)


def verify(report, pin):
    protocol = record.checked(pin)
    began = time.monotonic()
    inp = record.load(record.HERE / 'inputs.json')
    traces = record.sources(audit=True)
    assert report['source_traces'] == [{k: v for k, v in t.items() if k not in ['times', 'voltages']} for t in traces]
    scale = inp['integer_voltage_scale_per_V']
    budgets = [Q(v) * scale for v in inp['uniform_error_budgets_V']]
    assert all(e.denominator == 1 for e in budgets)
    budgets = list(map(int, budgets))
    path = record.HERE / 'results/quartets.csv.gz'
    tab = report['table']
    assert tab['path'] == 'results/quartets.csv.gz' and record.sha(path) == tab['gzip_sha256'] and path.stat().st_size == tab['gzip_bytes']
    with gzip.open(path, 'rb') as f:
        raw = f.read(16777217)
    assert len(raw) == tab['canonical_bytes'] < 16777216 and hashlib.sha256(raw).hexdigest() == tab['canonical_sha256']
    lines = iter(raw.decode().splitlines())
    assert next(lines) == 'trace,window,stride,start,refutation_mask'
    groups, screens = [], []
    old = {r['fit_id']: Q(r['minimum_uniform_error_V']) for r in record.shape()['window_fits']}
    for ti, t in enumerate(traces):
        sign = {'charge': 1, 'discharge': -1}[t['conditioning']]
        volts = [sign * v * scale for v in t['voltages']]
        assert all(v.denominator == 1 for v in volts)
        volts = list(map(int, volts))
        times = t['times']
        for wi, w in enumerate(inp['windows']):
            roles = []
            for stride in inp['source_index_strides']:
                g = {'trace': ti, 'window': wi, 'stride': stride, 'candidates': 0, 'clock_excluded': 0,
                     'eligible': 0, 'refuted': [0] * len(budgets), 'first_refuted_start': [None] * len(budgets)}
                for start in range(w['first_source_index'], 1441 - 3 * stride):
                    g['candidates'] += 1
                    ix = [start + n * stride for n in range(4)]
                    t0, t1, t2, t3 = [times[k] for k in ix]
                    if t0 + t2 == 2 * t1 and t1 + t3 == 2 * t2:
                        g['eligible'] += 1
                        values = tuple(volts[k] for k in ix)
                        answers = [decide(values, e) for e in budgets]
                        assert not any(answers[k] and not answers[k + 1] for k in range(len(budgets) - 1))
                        mask = 0
                        for k, result in enumerate(answers):
                            if not result:
                                mask += 2 ** k
                                g['refuted'][k] += 1
                                if g['first_refuted_start'][k] is None:
                                    g['first_refuted_start'][k] = start
                    else:
                        mask = -1
                        g['clock_excluded'] += 1
                    assert next(lines) == f'{ti},{wi},{stride},{start},{mask}'
                groups.append(g)
                roles.append(g)
            eta = old[t['id'] + ':' + w['id']]
            for j, e in enumerate(inp['uniform_error_budgets_V']):
                eligible = sum(g['eligible'] for g in roles)
                refused = sum(g['refuted'][j] for g in roles)
                screens.append({'trace': ti, 'window': wi, 'allowance_V': e, 'eligible_quartets': eligible, 'refuted_quartets': refused,
                    'old_shape_minimum_error_V': str(eta), 'old_shape_refuted': eta > Q(e),
                    'status': 'ARBITRARY_POSITIVE_SPECTRUM_REFUTED' if refused else 'NOT_EXCLUDED_BY_SELECTED_LOCAL_CLOSURES' if eligible else 'NO_CLOCK_EXACT_QUARTETS',
                    'additional_to_old_shape': refused > 0 and eta <= Q(e)})
        if time.monotonic() - began > protocol['phase_wall_seconds']:
            raise ValueError('audit phase wall cap')
    assert next(lines, None) is None
    counts = {'source_traces': len(traces), 'source_samples': sum(len(t['times']) for t in traces), 'trace_window_roles': 54,
        'lag_roles': len(groups), 'lag_budget_roles': len(groups) * len(budgets), 'candidates': sum(g['candidates'] for g in groups),
        'clock_excluded': sum(g['clock_excluded'] for g in groups), 'eligible_quartets': sum(g['eligible'] for g in groups),
        'empty_lag_roles': sum(g['candidates'] == 0 for g in groups), 'quartet_budget_decisions': sum(g['eligible'] for g in groups) * len(budgets),
        'refuted_quartets_by_budget': [sum(g['refuted'][j] for g in groups) for j in range(len(budgets))],
        'window_budget_statuses': dict(Counter(s['status'] for s in screens)), 'additional_window_budget_exclusions': sum(s['additional_to_old_shape'] for s in screens)}
    assert report['groups'] == groups and report['counts'] == counts and report['window_budget_screens'] == screens
    assert tab['rows'] == counts['candidates'] and tab['columns'] == 5
    expected = {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin,
        'source_binding_sha256': record.sha(record.HERE / 'source-binding.json'), 'source_traces': report['source_traces'],
        'counts': counts, 'groups': groups, 'window_budget_screens': screens, 'table': tab,
        'new_measurements': 0, 'new_source_bodies': 0, 'budgets_are_authored': True,
        'finite_positive_tau_realization_established': False, 'global_trace_realization_established': False,
        'equilibrium_voltage_identified': False, 'physical_validation': False, 'operating_authority': 'none'}
    assert report == expected and set(tab) == {'path', 'canonical_bytes', 'canonical_sha256', 'rows', 'columns', 'mask_definition', 'gzip_sha256', 'gzip_bytes'}
    assert tab['mask_definition'] == 'bit j=local closure refuted at budget j; -1=clock rejected'
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin,
        'study_sha256': record.sha(record.HERE / 'results/study.json'), 'counts': counts,
        'CSV_rows_checked': counts['candidates'], 'CSV_cells_checked': 5 * counts['candidates'],
        'independent_source_samples': 25938, 'primary_model_or_study_imported': False,
        'independent_algorithm': 'all half-plane line intersections and all vertex-chord stationary points',
        'shared_source_pins_theorem_and_model_premise': True, 'formal_proof_checker': False,
        'physical_validation': False, 'operating_authority': 'none'}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True)
    p.add_argument('--audit-sha256')
    a = p.parse_args()
    path = record.HERE / 'results/audit.json'
    if a.mode == 'capture' and path.exists():
        raise ValueError('preserve first audit')
    if record.sha(record.HERE / 'results/study.json') != a.study_sha256:
        raise ValueError('external study pin')
    if a.mode == 'replay' and record.sha(path) != a.audit_sha256:
        raise ValueError('external audit pin')
    obj = verify(record.load(record.HERE / 'results/study.json'), a.freeze_sha256)
    if a.mode == 'capture':
        record.write(path, obj)
    elif path.read_bytes() != record.encoded(obj):
        raise ValueError('exact independent audit replay')
    print({'status': 'PASS', 'mode': a.mode, 'audit_sha256': record.sha(path), 'counts': obj['counts']})
