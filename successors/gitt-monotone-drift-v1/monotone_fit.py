"""Certified two-parameter feasibility with variable nonnegative decline."""

from fractions import Fraction as Q
from itertools import chain, combinations, combinations_with_replacement
from math import ceil

from monotone_source import branch_coordinates, clip, need, pulse_tails, reader


def slope_box(prior):
    lo, hi = (Q(value) for value,_ in prior['rest']['outer'])
    need(lo<hi<0, 'strictly negative inherited slope bounds')
    return -hi, -lo


def domain(prior, ratios):
    lo, hi = slope_box(prior)
    a, b = map(Q, ratios)
    points = [(lo,a*lo), (hi,a*hi)]
    return points if a==b else points+[(hi,b*hi), (lo,b*lo)]


def gap(column, i, j, inner):
    if inner:
        return column[j][1]-column[i][0]
    return column[j][0]-column[i][1]


def constraints(active, rest, clocks, budget, scale, inner):
    _, kernel, _ = reader.parent_modules()
    base, rates = [], []
    for branch in (active, rest):
        current = kernel.coordinates(branch, branch.midpoint, scale)
        history = pulse_tails(branch, clocks, False, scale)
        for i,j in combinations_with_replacement(range(len(branch.samples)),2):
            first, last = branch.samples[i], branch.samples[j]
            dt = last[1]-first[1]
            dv = last[2]-first[2]
            for flip in range(1 if i==j else 2):
                k,l = (j,i) if flip else (i,j)
                coefficient_a = Q(gap(current,k,l,inner),scale)
                coefficient_b = Q(gap(history,k,l,inner),scale)
                falling = flip and not branch.recovering
                identity = ('rest' if branch.recovering else 'active', k, l)
                row = (identity, coefficient_a, coefficient_b,
                       2*budget+(dv if flip else -dv), dt if falling else Q(0))
                (rates if falling else base).append(row)
    return base, rates


def intersect(polygon, rows, rate=Q(0)):
    used = []
    for identity,a,b,c,dt in rows:
        limit = c+rate*dt
        if any(a*x+b*y>limit for x,y in polygon):
            polygon = clip(polygon,a,b,limit)
            used.append((identity,a,b,c,dt))
            if not polygon:
                break
    return polygon, used


def certificate(start, used, rate):
    # Slots that never cut the polygon are redundant. Greedy deletion leaves
    # a small infeasible subset in the bounded two-dimensional parameter box.
    live = list(used)
    for row in used:
        trial = [other for other in live if other is not row]
        if not intersect(start,trial,rate)[0]:
            live = trial
    need(0<len(live)<=3, 'small supporting constraint set')
    return [row[0] for row in live]


def trajectory(active, rest, clocks, budget, scale, point, rate):
    _, kernel, _ = reader.parent_modules()
    magnitude, weight = point
    bands = []
    for branch in (active, rest):
        current = kernel.coordinates(branch,branch.midpoint,scale)
        history = pulse_tails(branch,clocks,False,scale)
        bands.append([(v+magnitude*Q(xlo,scale)+weight*Q(hlo,scale),
                       v+magnitude*Q(xhi,scale)+weight*Q(hhi,scale))
                      for (_,_,v),(xlo,xhi),(hlo,hhi) in zip(branch.samples,current,history,strict=True)])
    times = [t for _,t,_ in active.samples]
    intercept = [max(upper-budget-rate*max(time-earlier,Q(0))
                     for earlier,(_,upper) in zip(times,bands[0],strict=True)) for time in times]
    need(all(hi-budget<=v<=lo+budget for v,(lo,hi) in zip(intercept,bands[0],strict=True)),
         'feasible loaded voltage envelope')
    recovery = (max(hi for _,hi in bands[1])+min(lo for lo,_ in bands[1]))/2
    need(all(hi-budget<=recovery<=lo+budget for lo,hi in bands[1]),'feasible recovery offset')
    return {'slope_magnitude_V_per_sqrt_s':magnitude,'history_weight_V_per_sqrt_s':weight,
            'active_offset_V':intercept[0],'active_decline_V':[intercept[0]-v for v in intercept],
            'rest_offset_V':recovery}


def fit(protocol, prior, active, rest, clocks, budget, ratios, inner, outer):
    scale = 1 << protocol['proof_bits']
    tick = Q(protocol['rate_bracket_tick_V_per_s'])
    start = domain(prior,ratios)
    inside,_ = intersect(start,inner[0])
    if not inside:
        outside, supports = intersect(start,outer[0])
        if outside:
            return {'ratios':ratios,'status':'UNRESOLVED_ROUNDING'}
        return {'ratios':ratios,'status':'EXCLUDED','supports':certificate(start,supports,Q(0))}
    x,y = inside[0]
    ceiling = max(max((a*x+b*y-c)/dt for _,a,b,c,dt in inner[1]), Q(0))
    low, high = -1, ceil(ceiling/tick)
    while high-low>1:
        mid = (low+high)//2
        if intersect(inside,inner[1],mid*tick)[0]:
            high = mid
        else:
            low = mid
    upper = high*tick
    witness = intersect(inside,inner[1],upper)[0][0]
    supports = []
    while low>=0:
        possible, used = intersect(start,chain(*outer), low*tick)
        if not possible:
            supports = certificate(start,used,low*tick)
            break
        low -= 1
    lower = max(low,0)*tick
    need(upper-lower<=tick*protocol['maximum_bracket_ticks'], 'rate enclosure resolution')
    return {'ratios':ratios,'status':'COMPATIBLE','rate_lower_V_per_s':lower,
            'rate_upper_V_per_s':upper,'lower_supports':supports,
            'witness':trajectory(active,rest,clocks,budget,scale,witness,upper)}


def universal_exclusion(prior, active, clocks, budget, scale, cap):
    _, kernel, _ = reader.parent_modules()
    coordinates,_,_ = branch_coordinates(active,clocks,cap,scale)
    minimum, maximum = slope_box(prior)
    best = None
    for i,j in combinations(range(len(active.samples)),2):
        dlo,_ = kernel.delta_bounds(*coordinates,i,j)
        gap_minimum = Q(dlo,scale)
        cap_voltage = max(-minimum*gap_minimum,-maximum*gap_minimum)
        margin = active.samples[j][2]-active.samples[i][2]-2*budget-cap_voltage
        if margin>0 and (best is None or margin>best['margin_V']):
            best = {'active_support':[i,j],'margin_V':margin,
                    'capped_active_gap_minimum_sqrt_s':gap_minimum}
    return best
