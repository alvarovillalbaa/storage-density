"""Floating proposals; exact full-point and all-rate certificates decide claims."""
from fractions import Fraction as F
import math
import inherited
import record


def initial_rates(p):
    c = p['initial_rates']
    return [F(0), *sorted({F(2)**k * F(m) for k in range(c['octave_first'], c['octave_last_inclusive'] + 1) for m in c['multipliers']} | {F(c['extra'])}), None]


def strict_boundary(values, budget):
    assert budget > 0, 'positive authored budget'
    lowest, low_index, violation, pair = values[0], 0, F(0), None
    for j, value in enumerate(values):
        if value - lowest > violation:
            violation, pair = value - lowest, [low_index, j]
        if value < lowest:
            lowest, low_index = value, j
    span = max(values) - min(values)
    return {'maximum_monotonic_violation_V': violation, 'pair_indices': pair, 'full_source_range_V': span,
        'nonattainment_exclusion': violation == 2 * budget and span > 2 * budget}


def floating_basis(a, x):
    if not a:
        return 1.
    if a == 1 or x is None:
        return 0.
    if not x:
        return float(1 - a)
    a, x = float(a), float(x)
    return math.exp(-a * x) * (-math.expm1(-(1 - a) * x)) / (-math.expm1(-x))


def linear(matrix, rhs):
    a = [list(row) + [float(b)] for row, b in zip(matrix, rhs, strict=True)]
    n = len(a)
    if not n or any(len(row) != n + 1 for row in a):
        raise ValueError('seed square basis')
    for j in range(n):
        pivot = max(range(j, n), key=lambda i: abs(a[i][j]))
        if abs(a[pivot][j]) < 1e-12:
            raise ValueError('seed singular basis')
        a[j], a[pivot] = a[pivot], a[j]
        d = a[j][j]
        a[j] = [v / d for v in a[j]]
        for i in range(n):
            if i != j:
                d = a[i][j]
                a[i] = [v - d * w for v, w in zip(a[i], a[j], strict=True)]
    return [row[-1] for row in a]


def normalized_weights(weights, n, bits):
    raw = {i: F(round(v * (1 << bits)), 1 << bits) for i, v in weights.items() if math.isfinite(v)}
    raw[n - 1] = raw.get(n - 1, F(0)) - sum(raw.values())
    norm = max(F(1), sum(map(abs, raw.values())))
    return [[i, v / norm] for i, v in sorted(raw.items()) if v]


def discover(alpha, values, rates, p):
    config = p['discovery']
    basis = [[floating_basis(a, x) for x in rates] for a in alpha]
    relative = [float((y - values[-1]) * 1000) for y in values]
    selected = set(config['initial_source_indices'])
    steps, last = [], None
    for iteration in range(config['maximum_row_generation_solves']):
        indices = sorted(selected)
        A, b = [], []
        for i in indices:
            A += [[1., -1., *basis[i], -1.], [-1., 1., *[-v for v in basis[i]], -1.]]
            b += [relative[i], -relative[i]]
        objective = [0.] * (len(rates) + 2) + [-1.]
        try:
            seed = inherited.Tableau(A, b, objective)
            x, active, variables = seed.solve()
            if not all(math.isfinite(v) for v in x):
                raise ValueError('nonfinite floating proposal')
            errors = [abs(x[0] - x[1] + sum(c * v for c, v in zip(x[2:-1], row)) - y) for row, y in zip(basis, relative)]
            last = (x, active, variables, A, objective, indices)
            steps.append({'iteration': iteration + 1, 'status': 'PROPOSED', 'source_indices': indices, 'pivots': seed.pivots,
                'floating_objective_mV': repr(x[-1]), 'floating_full_point_max_error_mV': repr(max(errors))})
            if max(errors) <= x[-1] + float(F(config['floating_residual_tolerance_mV'])):
                break
            new = [i for i in sorted(range(len(errors)), key=lambda i: (-errors[i], i)) if i not in selected][:config['add_rows_per_solve']]
            if not new:
                break
            selected.update(new)
        except ValueError as e:
            steps.append({'iteration': iteration + 1, 'status': 'SEED_FAILURE_RETAINED', 'source_indices': indices, 'reason': str(e)})
            break
    weights, reason = {}, None
    if last is None:
        masses, offset = [F(0)] * len(rates), F(0)
        reason = 'NO_VALID_FLOATING_PROPOSAL'
    else:
        x, active, variables, A, objective, indices = last
        scale = 1 << config['coefficient_rounding_bits']
        masses = [F(round(max(0., v) * scale), scale * 1000) for v in x[2:-1]]
        offset = F(round((x[0] - x[1]) * scale), scale * 1000)
        try:
            if len(active) != len(variables):
                raise ValueError('seed basis cardinality')
            multipliers = linear([[A[j][v] for j in active] for v in variables], [objective[v] for v in variables])
            for j, w in zip(active, multipliers, strict=True):
                i = indices[j // 2]
                weights[i] = weights.get(i, 0.) + (w if j % 2 else -w)
            if not all(math.isfinite(v) for v in weights.values()):
                raise ValueError('nonfinite signed proposal')
        except ValueError as e:
            reason, weights = str(e), {}
    return {'rates_x': rates, 'masses_V': masses, 'offset_relative_to_last_V': offset,
        'raw_signed_weights': normalized_weights(weights, len(values), config['raw_weight_rounding_bits']),
        'floating_steps': steps, 'weight_seed_failure': reason}


def primal(proposal, alpha, values):
    slow = F(1, 1 << 32)
    fast = 64 / min(a for a in alpha if a > 0)
    modes = []
    for x, c in zip(proposal['rates_x'], proposal['masses_V'], strict=True):
        c = F(c)
        assert c >= 0
        if c:
            finite = fast if x is None else slow if not F(x) else F(x)
            modes.append({'discovery_x': None if x is None else F(x), 'finite_x': finite, 'mass_V': c})
    predictions, upper, worst = [], F(0), 0
    offset = F(proposal['offset_relative_to_last_V'])
    for i, (a, y) in enumerate(zip(alpha, values, strict=True)):
        lo = hi = values[-1] + offset
        for mode in modes:
            left, right = inherited.kernel.ratio(a, mode['finite_x'])
            lo += mode['mass_V'] * left
            hi += mode['mass_V'] * right
        scale = 1 << 40
        left, right = (lo * scale).__floor__(), (hi * scale).__ceil__()
        error = max(abs(F(left, scale) - y), abs(F(right, scale) - y))
        if error > upper:
            upper, worst = error, i
        predictions.append([left, right])
    return {'finite_modes': modes, 'anchor_last_oriented_V': values[-1], 'offset_relative_to_last_V': offset,
        'full_point_error_upper_V': upper, 'worst_source_index': worst, 'source_points_checked': len(values),
        'prediction_enclosure_dyadic_bits': 40, 'prediction_enclosures': predictions,
        'prediction_enclosure_sha256': record.digest(predictions)}


def certify(proposal, alpha, values, p):
    q = [[i, F(v)] for i, v in proposal['raw_signed_weights']]
    assert len({i for i, v in q}) == len(q) and all(type(i) is int and 0 <= i < len(values) for i, v in q)
    assert sum(v for i, v in q) == 0 and sum(abs(v) for i, v in q) <= 1
    cover = inherited.kernel.cover(q, alpha, p)
    repaired = inherited.kernel.repair(q, cover['B_upper'], len(values))
    return {'primal': primal(proposal, alpha, values), 'cover': cover, 'repaired_weights': repaired,
        'all_rate_error_lower_V': sum(v * values[i] for i, v in repaired)}


def enrich(rates, certificate):
    witness = certificate['cover']['lower_witness']
    x = witness['x']
    if witness['kind'] != 'POINT' or x is None or F(x) <= 0:
        return rates
    x = F(x)
    result = sorted({F(v) for v in rates if v is not None} | {x * F(3, 4), x, x * F(5, 4)}) + [None]
    return result
