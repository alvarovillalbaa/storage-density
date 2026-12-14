"""Logarithmic well roots and closed-form cosine entropy; no primary import."""
from fractions import Fraction as Q
import record

primitive = record.module('_projection_defect_integer_log', record.OWNER/'successors/surface-energy-v1/audit.py')


def outward(lo, hi):
    scale = 2**80
    return [Q((lo*scale).__floor__(), scale), Q((hi*scale).__ceil__(), scale)]


def ratio(u):
    a, b = primitive.logarithm((Q(1, 2)+u)/(Q(1, 2)-u))
    return [a/(2*u), b/(2*u)]


def well(lam):
    if lam == 2:
        return {'amplitude': [Q(0), Q(0)], 'depth': [Q(0), Q(0)]}
    if not 2 < lam <= Q(21, 10):
        raise ValueError('secondary effective interaction domain')
    a, b = Q(0), Q(1, 4)
    if ratio(b)[0] <= lam:
        raise ValueError('secondary effective root bracket')
    for _ in range(96):
        m = (a+b)/2
        lo, hi = ratio(m)
        if hi < lam:
            a = m
        elif lo > lam:
            b = m
        else:
            raise ValueError('secondary root comparison unresolved')
    m = (a+b)/2
    # Natural root satisfies V'(root)=0; Taylor bounds its minimum from midpoint.
    pl, ph = primitive.logarithm(1+2*m)
    ql, qh = primitive.logarithm(1-2*m)
    vlow = (Q(1, 2)+m)*pl+(Q(1, 2)-m)*ql-lam*m*m
    vhigh = (Q(1, 2)+m)*ph+(Q(1, 2)-m)*qh-lam*m*m
    curvature = 4/(1-4*b*b)+2*lam
    error = curvature*(b-a)**2/8
    return {'amplitude': [a, b], 'depth': outward(max(Q(0), -vhigh-error), -vlow+error)}


def cosine(w, stiffness, q):
    if not q:
        return [Q(0), Q(0)]
    if not 0 < q < Q(1, 4):
        raise ValueError('secondary interior cosine amplitude')
    slo, shi = primitive.root(1-4*q)
    # H(q)=log((1+sqrt(1-4q))/2)+1-sqrt(1-4q).
    low = primitive.logarithm((1+slo)/2)[0]+1-shi+(stiffness-w/2)*q
    high = primitive.logarithm((1+shi)/2)[1]+1-slo+(stiffness-w/2)*q
    return outward(low, high)


def bounds(interaction, interval):
    w, blo, bhi = Q(interaction), Q(interval[0]), Q(interval[1])
    if w <= 2 or not 0 < blo <= bhi < 2*w-4:
        raise ValueError('secondary subcritical mean-half branch')
    A = w-2
    left = max(Q(0), A-2*bhi)
    right = max(Q(0), A-2*blo)
    minimum = well(2+right)
    q = left/2
    probe = [cosine(w, blo, q)[0], cosine(w, bhi, q)[1]]
    lower, quartic = max(Q(0), -probe[1]), 3*right*right/16
    upper = min(quartic, minimum['depth'][1])
    if lower > upper or (left > 0 and lower <= 0):
        raise ValueError('secondary strict projection bracket')
    return {'status': 'EXACT_GLOBAL_MINIMUM_BY_PARENT' if right == 0 else 'POSITIVE_PROJECTION_DEFICIT_GLOBAL_GAP_BOUNDED' if lower > 0 else 'GATE_STRADDLING_GLOBAL_GAP_BOUNDED',
        'effective_excess_interval': [left, right], 'effective_interaction_for_uniform_upper': 2+right,
        'effective_binodal_amplitude_interval': minimum['amplitude'], 'effective_bulk_depth_interval': minimum['depth'],
        'quartic_projection_deficit_upper': quartic, 'projection_deficit_interval': [lower, upper],
        'fundamental_global_energy_gap_interval': [Q(0), upper], 'even_component_L2_squared_upper_for_global_minimizer': 3*right/4,
        'cosine_squared_amplitude': q, 'cosine_energy_minus_uniform_interval': probe,
        'scaled_stiffness_interval': [4*blo, 4*bhi], 'scaled_minimum_identified_by_parent': 4*blo >= A/2,
        'scaled_minimum_class': 'UNIFORM' if 4*blo >= 2*A else 'REFLECTED_FUNDAMENTALS' if 4*bhi < 2*A and 4*blo >= A/2 else 'INTERVAL_OR_THEOREM_UNRESOLVED',
        'global_fundamental_failure_proven': False, 'new_global_fundamental_certificate': False}
