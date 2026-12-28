"""Float endpoint proposals with exact monotone-profile endpoint certificates."""
from fractions import Fraction as F
import math
import record
import sources

numeric = sources.module('_profile_primary_numeric', record.OWNER / 'successors/continuum-dual-v1/kernel.py')


def floating_ratio(a, x):
    if not a:
        return 1.
    if a == 1 or x is None:
        return 0.
    if not x:
        return 1. - float(a)
    a, x = float(a), float(x)
    return math.exp(-a * x) * (-math.expm1(-(1 - a) * x)) / (-math.expm1(-x))


def base_intervals(alpha, primal, mode):
    mass, current = F(mode['mass_V']), F(mode['finite_x'])
    assert mass > 0 and current > 0
    assert len(alpha) == len(primal['prediction_enclosures']) and primal['prediction_enclosure_dyadic_bits'] == 40
    result = []
    for a, (lo, hi) in zip(alpha, primal['prediction_enclosures'], strict=True):
        left, right = numeric.ratio(a, current)
        result.append((F(lo, 1 << 40) - mass * right, F(hi, 1 << 40) - mass * left))
    return result


def endpoint(alpha, values, bases, mass, x, budget):
    upper, lower_margin, low_margin, worst, lower_index, upper_index = F(0), F(0), F(0), 0, None, None
    for i, (a, y, (base_lo, base_hi)) in enumerate(zip(alpha, values, bases, strict=True)):
        lo, hi = numeric.ratio(a, x)
        lo, hi = base_lo + mass * lo, base_hi + mass * hi
        error = max(abs(lo - y), abs(hi - y))
        if error > upper:
            upper, worst = error, i
        if lo - y - budget > lower_margin:
            lower_margin, lower_index = lo - y - budget, i
        if y - budget - hi > low_margin:
            low_margin, upper_index = y - budget - hi, i
    scale = 1 << 40
    bound = F((upper * scale).__ceil__(), scale)
    return {'x': x, 'kind': 'INFINITE_LIMIT' if x is None else 'ZERO_LIMIT' if x == 0 else 'FINITE',
        'error_upper_V': bound, 'source_points_checked': len(values), 'worst_source_index': worst,
        'feasible': bound <= budget,
        'above_corridor_margin_lower_V': F((lower_margin * scale).__floor__(), scale), 'above_corridor_source_index': lower_index,
        'below_corridor_margin_lower_V': F((low_margin * scale).__floor__(), scale), 'below_corridor_source_index': upper_index}


def outside(alpha, values, bases, mass, x, index, direction, budget):
    assert direction in ['LOWER_RATE', 'UPPER_RATE']
    assert x > 0 and type(index) is int and 0 <= index < len(values)
    lo, hi = numeric.ratio(alpha[index], x)
    lo, hi = bases[index][0] + mass * lo, bases[index][1] + mass * hi
    margin = lo - values[index] - budget if direction == 'LOWER_RATE' else values[index] - budget - hi
    margin = F((margin * (1 << 40)).__floor__(), 1 << 40)
    return {'x': x, 'source_index': index, 'direction': direction, 'margin_lower_V': margin, 'excluded': margin > 0}


def float_model(alpha, primal, mode_index):
    modes = primal['finite_modes']
    mass = float(F(modes[mode_index]['mass_V']))
    anchor = float(F(primal['anchor_last_oriented_V']) + F(primal['offset_relative_to_last_V']))
    base = [anchor + sum(float(F(m['mass_V'])) * floating_ratio(a, F(m['finite_x'])) for j, m in enumerate(modes) if j != mode_index) for a in alpha]
    return mass, base


def root_proposal(alpha, values, primal, mode_index, direction, p):
    exact_current = F(primal['finite_modes'][mode_index]['finite_x'])
    current = float(exact_current)
    mass, base = float_model(alpha, primal, mode_index)
    ys = list(map(float, values))
    budget = float(F(p['budget_V']))
    def violation(x):
        errors = [b + mass * floating_ratio(a, x) - y for a, b, y in zip(alpha, base, ys)]
        if direction == 'UPPER_RATE':
            errors = [-e for e in errors]
        index = max(range(len(errors)), key=lambda i: (errors[i], -i))
        return errors[index] - budget, index
    lo, hi = (0., current) if direction == 'LOWER_RATE' else (current, current * 2)
    if direction == 'UPPER_RATE':
        for _ in range(p['discovery']['maximum_upper_bracket_doublings']):
            if violation(hi)[0] > 0:
                break
            hi *= 2
        else:
            return {'status': 'BRACKET_LIMIT', 'root_x': None, 'candidates': []}
    for _ in range(p['discovery']['floating_bisections']):
        mid = (lo + hi) / 2
        if mid in [lo, hi]:
            break
        v = violation(mid)[0]
        if (v > 0) == (direction == 'LOWER_RATE'):
            lo = mid
        else:
            hi = mid
    root = (lo + hi) / 2
    candidates = []
    for text in p['discovery']['relative_backoffs']:
        backoff = float(F(text))
        if direction == 'LOWER_RATE':
            outer, inner = root * (1 - backoff), min(current, root * (1 + backoff))
        else:
            inner, outer = max(current, root * (1 - backoff)), root * (1 + backoff)
        if not 0 < inner or not 0 < outer or not math.isfinite(inner + outer):
            continue
        inner = min(exact_current, F.from_float(inner)) if direction == 'LOWER_RATE' else max(exact_current, F.from_float(inner))
        candidates.append({'backoff': text, 'inner_x': inner, 'outer_x': F.from_float(outer),
            'outer_source_index': violation(outer)[1]})
    return {'status': 'PROPOSED', 'root_x': F.from_float(root), 'candidates': candidates}


def side(alpha, values, bases, primal, mode_index, direction, p, proposal=None, allow_discovery=True):
    assert direction in ['LOWER_RATE', 'UPPER_RATE']
    mode = primal['finite_modes'][mode_index]
    mass, current, budget = F(mode['mass_V']), F(mode['finite_x']), F(p['budget_V'])
    limit = F(0) if direction == 'LOWER_RATE' else None
    closure = endpoint(alpha, values, bases, mass, limit, budget)
    key = 'above_corridor_margin_lower_V' if direction == 'LOWER_RATE' else 'below_corridor_margin_lower_V'
    if closure['feasible']:
        return {'direction': direction, 'status': 'LIMIT_COMPATIBLE', 'closure': closure, 'inner_x': limit, 'outer_x': limit,
            'proposal': None, 'attempts': [], 'relative_boundary_gap': F(0)}
    if closure[key] <= 0:
        return {'direction': direction, 'status': 'UNRESOLVED_CLOSURE', 'closure': closure, 'inner_x': current, 'outer_x': limit,
            'proposal': None, 'attempts': [], 'relative_boundary_gap': None}
    if proposal is None:
        assert allow_discovery, 'captured boundary proposal required'
        proposal = root_proposal(alpha, values, primal, mode_index, direction, p)
    attempts = []
    for candidate in proposal['candidates']:
        inner_x, outer_x = F(candidate['inner_x']), F(candidate['outer_x'])
        inner = endpoint(alpha, values, bases, mass, inner_x, budget)
        outer = outside(alpha, values, bases, mass, outer_x, candidate['outer_source_index'], direction, budget)
        attempts.append({'inner': inner, 'outer': outer, 'backoff': candidate['backoff']})
        if inner['feasible'] and outer['excluded']:
            return {'direction': direction, 'status': 'BOUNDARY_ENCLOSED', 'closure': closure, 'inner_x': inner_x, 'outer_x': outer_x,
                'proposal': proposal, 'attempts': attempts, 'relative_boundary_gap': abs(outer_x - inner_x) / inner_x}
    return {'direction': direction, 'status': 'UNRESOLVED_BOUNDARY', 'closure': closure, 'inner_x': current, 'outer_x': limit,
        'proposal': proposal, 'attempts': attempts, 'relative_boundary_gap': None}
