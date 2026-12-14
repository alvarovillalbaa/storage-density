"""Exact signed barycentric functionals at the actual source times."""
from fractions import Fraction as Q
from functools import lru_cache
import hashlib
from math import prod
import records


@lru_cache(maxsize=16384)
def _relative_weights(times):
    if len(times) < 2 or times[0] != 0 or any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError('distinct ordered times')
    k = len(times) - 1
    raw = [Q((-1) ** k, prod(t - other for m, other in enumerate(times) if m != j)) for j, t in enumerate(times)]
    norm = sum(map(abs, raw))
    return tuple(v / norm for v in raw)


def weights(times):
    times = tuple(map(Q, times))
    return _relative_weights(tuple(t - times[0] for t in times))


def group(times, values, order, stride, first=0):
    if len(times) != len(values) or type(order) is not int or order < 1 or type(stride) is not int or stride < 1:
        raise ValueError('stencil domain')
    n = len(times) - order * stride
    if n <= 0:
        raise ValueError('no complete stencil')
    best = Q(-1)
    negative = 0
    hasher = hashlib.sha256()
    witness = None
    for i in range(n):
        indices = [i + j * stride for j in range(order + 1)]
        a = weights([times[j] for j in indices])
        margin = sum(c * values[j] for c, j in zip(a, indices))
        bound = max(Q(0), -margin)
        hasher.update(records.encoded([first + i, margin]))
        negative += margin < 0
        if bound > best:
            best = bound
            witness = {'source_indices': [first + j for j in indices], 'normalized_signed_coefficients': a,
                       'oriented_margin_V': margin, 'necessary_error_V': bound,
                       'single_halfspace_attaining_perturbations_V': [bound * (1 if c > 0 else -1) for c in a]}
    return {'order': order, 'source_index_stride': stride, 'stencils': n, 'negative_margins': negative,
            'maximum_necessary_error_V': best, 'ordered_margin_sha256': hasher.hexdigest(), 'critical_witness': witness}


def counterexample(inp):
    times = list(map(Q, inp['counterexample_times_h']))
    p = list(map(Q, inp['counterexample_polynomial_V']))
    values = [sum(c * t ** j for j, c in enumerate(p)) for t in times]
    a, b = map(Q, inp['counterexample_interval_h'])
    assert a == 0 and b == 1 and len(p) == 4 and p[2] > 0 and p[3] > 0
    d1 = [p[1], p[1] + 2 * p[2] + 3 * p[3]]
    d2 = [2 * p[2], 2 * p[2] + 6 * p[3]]
    r = group(times, values, 3, 1)
    assert d1[1] < 0 < d2[0] and r['maximum_necessary_error_V'] > 0
    return {'times_h': times, 'oriented_values_V': values, 'first_derivative_bounds_V_per_h': d1,
            'second_derivative_bounds_V_per_h2': d2, 'third_derivative_V_per_h3': 6 * p[3], 'third_order_test': r,
            'decreasing_convex_on_whole_interval': True, 'positive_RC_exact_interpolant_possible': False,
            'authored_not_source_data': True, 'joint_RC_minimum_error_solved': False}
