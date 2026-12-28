"""Concave integral brackets and inventory-preserving regularized transitions."""
from decimal import Decimal as D
from fractions import Fraction as Q
from functools import lru_cache
import record

old = record.module('_surface_old_directed_decimal', record.OWNER / 'successors/binary-global-v1/interval.py')
machin = record.module('_surface_old_machin', record.OWNER / 'successors/stationary-branch-v1/numeric.py')
I = old.I


def outward(lo, hi, bits=80):
    scale = 2**bits
    return [Q((Q(lo)*scale).__floor__(), scale), Q((Q(hi)*scale).__ceil__(), scale)]


def box(v):
    a, b = [I(Q(x)) for x in v]
    return I(a.lo, b.hi)


def free(c, w):
    return c*c.ln()+(1-c)*(1-c).ln()+I(w)*c*(1-c)


@lru_cache(maxsize=1)
def pi():
    a, b = machin.pi_bounds()
    return outward(a, b)


def integrand(profile, t):
    if t == 0:
        return [Q(0), Q(0)]
    c = box(profile['a'])*(1-t)+I(t/2)
    W = free(c, Q(profile['w']))-box(profile['minimum'])
    assert W.hi > 0
    g = I(max(D(0), W.lo), W.hi)*2
    root = g.sqrt()
    return outward(root.lo, root.hi)


def quadrature(nodes, d, count, start=0):
    assert len(nodes) == 2*count+1 and 0 <= start < count
    lower = sum((nodes[2*i][0]+nodes[2*i+2][0] for i in range(start, count)), Q(0))*d[0]/(2*count)
    upper = sum((nodes[2*i+1][1] for i in range(start, count)), Q(0))*d[1]/count
    assert 0 <= lower <= upper
    return outward(lower, upper)


def integral_profile(profile, p):
    M = p['quadrature_cells_per_half']
    nodes = [integrand(profile, Q(i, 2*M)) for i in range(2*M+1)]
    a = list(map(Q, profile['a']))
    d = [1-2*a[1], 1-2*a[0]]
    J = quadrature(nodes, d, M)
    assert J[0] > 0 and (J[1]-J[0])/J[0] <= Q(p['maximum_integral_relative_width'])
    return {'w': profile['w'], 'nodes': nodes}, {'w': profile['w'], 'a': profile['a'], 'd': d, 'barrier': profile['barrier'],
        'J': J, 'surface_coefficient_over_sqrt_b': outward(J[0]/pi()[1], J[1]/pi()[0]),
        'truncated_J': {str(N): quadrature(nodes, d, M, 2*M//N) for N in p['resolution_levels']}}


def finite(view, profile, N):
    cap = Q(view['width_cap_lower'])
    epsilon = (cap/N**2)**2
    B = list(map(Q, profile['barrier']))
    d = list(map(Q, profile['d']))
    beta = cap/2
    factor = beta/N**2-Q(1, 4*N**4)
    forcing = max(Q(0), 4*B[0]*factor)
    crossing = epsilon*Q(profile['truncated_J'][str(N)][0])
    lower = min(forcing, crossing)
    eta = I(2*epsilon).sqrt()
    upper = epsilon*(Q(profile['J'][1])+d[1]*Q(eta.hi))
    assert 0 <= lower <= upper
    scaled = outward(lower/(pi()[1]*epsilon), upper/(pi()[0]*epsilon))
    width = cap/N**2
    assert width < cap and pi()[1]*epsilon < cap
    return {'role_id': view['view_id']+':N'+str(N), 'view_id': view['view_id'], 'N': N, 'epsilon': epsilon,
        'b_exact_definition': 'pi^2*epsilon^2', 'b_interval': outward(pi()[0]**2*epsilon**2, pi()[1]**2*epsilon**2),
        'transition_width_upper': width, 'minimum_plateau_length_lower': beta-width/2, 'inventory_residual': '0',
        'avoid_one_well_energy_lower': forcing, 'cross_both_wells_energy_lower': crossing,
        'all_field_energy_excess_lower': lower, 'regularized_trial_energy_excess_upper': upper,
        'infimum_excess_over_sqrt_b': scaled, 'old_recovery_coefficient_upper': view['recovery_coefficient_upper'],
        'old_recovery_upper_strictly_improved': scaled[1] < Q(view['recovery_coefficient_upper']),
        'lower_bound_branch': 'CROSSING' if crossing <= forcing else 'AVOIDANCE', 'stationary_optimizer_computed': False}
