"""Entropy-series bulk floors, explicit cosine obstructions and symmetry bounds."""
from fractions import Fraction as Q
from math import comb

BITS, TERMS, STEPS = 160, 128, 96


def rounded(lo, hi, bits=BITS):
    scale = 2**bits
    return [Q((Q(lo)*scale).__floor__(), scale), Q((Q(hi)*scale).__ceil__(), scale)]


def derivative_ratio(u):
    if not 0 < u <= Q(1, 4):
        raise ValueError('positive effective-well amplitude <=1/4')
    r = 4*u*u
    powerlo, powerhi, lo, hi = Q(1), Q(1), Q(0), Q(0)
    for j in range(TERMS):
        a, b = rounded(2*powerlo/(2*j+1), 2*powerhi/(2*j+1))
        lo += a
        hi += b
        powerlo, powerhi = rounded(powerlo*r, powerhi*r)
    tail = 2*powerhi/((2*TERMS+1)*(1-r))
    return rounded(lo, hi+tail)


def binodal(lam):
    lam = Q(lam)
    if lam == 2:
        return [Q(0), Q(0)]
    if not 2 < lam <= Q(21, 10):
        raise ValueError('registered effective interaction in (2,2.1]')
    lo, hi = Q(0), Q(1, 4)
    if derivative_ratio(hi)[0] <= lam:
        raise ValueError('effective well root not enclosed')
    for _ in range(STEPS):
        mid = (lo+hi)/2
        a, b = derivative_ratio(mid)
        if b < lam:
            lo = mid
        elif a > lam:
            hi = mid
        else:
            raise ValueError('effective root comparison unresolved')
    return [lo, hi]


def bulk_depth(lam):
    a, b = binodal(lam)
    if not b:
        return {'amplitude': [a, b], 'depth': [Q(0), Q(0)]}
    rlo, rhi = 4*a*a, 4*b*b
    low = high = Q(0)
    for n in range(2, TERMS+1):
        term = rounded(rlo**n/(2*n*(2*n-1)), rhi**n/(2*n*(2*n-1)))
        low += term[0]
        high += term[1]
    high += rhi**(TERMS+1)/(2*(TERMS+1)*(2*TERMS+1)*(1-rhi))
    vlow, vhigh = rounded(-(lam-2)*b*b+low, -(lam-2)*a*a+high)
    return {'amplitude': [a, b], 'depth': rounded(max(Q(0), -vhigh), -vlow, 80)}


def cosine_energy(w, b, q):
    if q == 0:
        return [Q(0), Q(0)]
    if not 0 < q < Q(1, 4):
        raise ValueError('interior squared cosine amplitude')
    low = high = Q(0)
    for n in range(1, 49):
        term = Q(comb(2*n, n), 2*n*(2*n-1))*q**n
        a, z = rounded(term, term)
        low += a
        high += z
    r = 4*q
    tail = r**49/(98*97*(1-r))
    return rounded(low+(b-w/2)*q, high+tail+(b-w/2)*q, 80)


def bounds(w, interval):
    w, (blo, bhi) = Q(w), list(map(Q, interval))
    if w <= 2 or not 0 < blo <= bhi < 2*(w-2):
        raise ValueError('accepted subcritical mean-half branch domain')
    A = w-2
    dl, dh = max(Q(0), A-2*bhi), max(Q(0), A-2*blo)
    exact = dh == 0
    well = bulk_depth(2+dh)
    q = dl/2
    probe = [cosine_energy(w, blo, q)[0], cosine_energy(w, bhi, q)[1]]
    lower = max(Q(0), -probe[1])
    quartic = 3*dh*dh/16
    upper = min(quartic, well['depth'][1])
    if not 0 <= lower <= upper or (dl > 0 and lower == 0):
        raise ValueError('strict projection-deficit bracket')
    return {'status': 'EXACT_GLOBAL_MINIMUM_BY_PARENT' if exact else 'POSITIVE_PROJECTION_DEFICIT_GLOBAL_GAP_BOUNDED' if lower > 0 else 'GATE_STRADDLING_GLOBAL_GAP_BOUNDED',
        'effective_excess_interval': [dl, dh], 'effective_interaction_for_uniform_upper': 2+dh,
        'effective_binodal_amplitude_interval': well['amplitude'], 'effective_bulk_depth_interval': well['depth'],
        'quartic_projection_deficit_upper': quartic, 'projection_deficit_interval': [lower, upper],
        'fundamental_global_energy_gap_interval': [Q(0), upper], 'even_component_L2_squared_upper_for_global_minimizer': 3*dh/4,
        'cosine_squared_amplitude': q, 'cosine_energy_minus_uniform_interval': probe,
        'scaled_stiffness_interval': [4*blo, 4*bhi], 'scaled_minimum_identified_by_parent': 4*blo >= A/2,
        'scaled_minimum_class': 'UNIFORM' if 4*blo >= 2*A else 'REFLECTED_FUNDAMENTALS' if 4*bhi < 2*A and 4*blo >= A/2 else 'INTERVAL_OR_THEOREM_UNRESOLVED',
        'global_fundamental_failure_proven': False, 'new_global_fundamental_certificate': False}
