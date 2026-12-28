"""Exact directed bounds for common-slope voltage strips."""

from fractions import Fraction as Q
from itertools import combinations
from math import isqrt, lcm


def root(x, scale):
    square = x*scale**2
    lower = isqrt(square.numerator//square.denominator)
    return lower, lower+(lower**2 != square)


def coordinates(branch, timing, scale):
    on, off = timing
    result = []
    for _, time, _ in branch.samples:
        ll, lu = root(time-on, scale)
        if branch.recovering:
            rl, ru = root(time-off, scale)
            ll, lu = ll-ru, lu-rl
        result.append((ll,lu))
    return result


def delta_bounds(lower, upper, i, j):
    left = lower[j][0]-lower[i][1]
    right = upper[j][1]-upper[i][0]
    if not 0 < left <= right:
        raise ValueError('time coordinate separation could not be enclosed')
    return left, right


def tighter(old, new, maximum):
    if old is None:
        return new
    lhs = new[0]*old[1]
    rhs = old[0]*new[1]
    return new if (lhs > rhs if maximum else lhs < rhs) else old


def strips(branch, budgets, scale):
    volt_scale = lcm(*(v.denominator for _,_,v in branch.samples), *(e.denominator for e in budgets))
    voltage = [int(v*volt_scale) for _,_,v in branch.samples]
    allowances = [int(2*e*volt_scale) for e in budgets]
    left,right = (coordinates(branch, timing, scale) for timing in branch.extremes)
    center = coordinates(branch, branch.midpoint, scale)
    endpoints = [[None]*6 for _ in budgets]
    for i,j in combinations(range(len(branch.samples)),2):
        pair = (branch.samples[i][0],branch.samples[j][0])
        g_lo,g_hi = delta_bounds(left,right,i,j)
        c_lo,c_hi = delta_bounds(center,center,i,j)
        change = voltage[j]-voltage[i]
        for margin, support in zip(allowances,endpoints,strict=True):
            lo,hi = change-margin, change+margin
            # The quotient reverses its denominator order when its numerator is negative.
            out_lo,in_lo = (g_hi,g_lo) if lo >= 0 else (g_lo,g_hi)
            in_hi,out_hi = (g_hi,g_lo) if hi >= 0 else (g_lo,g_hi)
            mid_lo = c_lo if lo >= 0 else c_hi
            mid_hi = c_hi if hi >= 0 else c_lo
            choices = [(lo,out_lo),(hi,out_hi),(lo,in_lo),(hi,in_hi),(lo,mid_lo),(hi,mid_hi)]
            for k,(num,den) in enumerate(choices):
                support[k] = tighter(support[k],(num,den,pair),maximum=k%2==0)
    def exact(term):
        return Q(term[0]*scale,term[1]*volt_scale)

    return [([exact(x) for x in items], [items[0][2],items[1][2]]) for items in endpoints]


def witness(lo, hi):
    return str((lo+hi)/2) if lo <= hi else None


def branch_record(strip):
    bounds, pairs = strip
    return {'outer': [[str(bounds[i]),list(pairs[i])] for i in (0,1)],
            'all_timing_slope': witness(*bounds[2:4]), 'midpoint_slope': witness(*bounds[4:6])}


def evaluate(rest, budgets, scale, active_strips):
    combined = []
    for e,a,r in zip(budgets,active_strips,strips(rest,budgets,scale),strict=True):
        intersections = [max(a[0][i],r[0][i]) if i%2==0 else min(a[0][i],r[0][i]) for i in range(6)]
        global_slope = witness(*intersections[2:4])
        middle_slope = witness(*intersections[4:6])
        if global_slope is not None:
            status, slope = 'ALL_TIMINGS', global_slope
        elif middle_slope is not None:
            status, slope = 'MIDPOINT_WITNESS', middle_slope
        elif intersections[0] > intersections[1]:
            status, slope = 'EXCLUDED', None
        else:
            status, slope = 'UNRESOLVED', None
        active_report, rest_report = branch_record(a), branch_record(r)
        separate = active_report['midpoint_slope'] is not None and rest_report['midpoint_slope'] is not None
        combined.append({'budget_V':str(e), 'status':status, 'shared_slope':slope,
                         'slope_mismatch':status=='EXCLUDED' and separate,
                         'active':active_report, 'rest':rest_report})
    return combined
