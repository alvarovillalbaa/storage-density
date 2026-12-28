"""Directed root-time enclosures and shared-slope history certificates."""

from fractions import Fraction as Q
from itertools import combinations
from math import ceil, floor, lcm

from reader import parent_modules


def add(left,right):
    return [(lo+a,hi+b) for (lo,hi),(a,b) in zip(left,right,strict=True)]


def scale_by(values, weight):
    return [(floor(weight*lo),ceil(weight*hi)) for lo,hi in values]


def pulse_tails(branch, clocks, largest, scale):
    _,kernel,_ = parent_modules()
    edges = []
    for clock in clocks:
        a,b,c,d = clock.start_lower,clock.start_upper,clock.stop_lower,clock.stop_upper
        if largest:
            edges.append((a,d))
        else:
            on = b if a is None else (a+b)/2
            edges.append((on,(c+d)/2))
    result = []
    for _,time,_ in branch.samples:
        low = high = 0
        for start,stop in edges:
            # An infinite-past onset is a zero contribution to centered differences.
            alo,ahi = (0,0) if start is None else kernel.root(time-start,scale)
            blo,bhi = kernel.root(time-stop,scale)
            low += alo-bhi
            high += ahi-blo
        result.append((low,high))
    return result


def branch_coordinates(branch, clocks, cap, scale):
    _,kernel,_ = parent_modules()
    low,high = [kernel.coordinates(branch,t,scale) for t in branch.extremes]
    tail = scale_by(pulse_tails(branch,clocks,True,scale),cap)
    if branch.recovering:
        high = add(high,tail)
    else:
        low = add(low,tail)
    center = kernel.coordinates(branch,branch.midpoint,scale)
    finite_tail = pulse_tails(branch,clocks,False,scale)
    return (low,high),center,finite_tail


def strips(branch, coordinates, budgets, scale, outer):
    _,kernel,_ = parent_modules()
    volt_scale = lcm(*(v.denominator for _,_,v in branch.samples),*(b.denominator for b in budgets))
    volts = [int(v*volt_scale) for _,_,v in branch.samples]
    margins = [int(2*b*volt_scale) for b in budgets]
    bounds = [[None,None] for _ in budgets]
    left,right = coordinates
    for i,j in combinations(range(len(branch.samples)),2):
        lo,hi = kernel.delta_bounds(left,right,i,j)
        ids = (branch.samples[i][0],branch.samples[j][0])
        change = volts[j]-volts[i]
        for margin,extreme in zip(margins,bounds,strict=True):
            a,b = change-margin,change+margin
            den_a = hi if (a>=0)==outer else lo
            den_b = lo if (b>=0)==outer else hi
            extreme[0] = kernel.tighter(extreme[0],(a,den_a,ids),maximum=True)
            extreme[1] = kernel.tighter(extreme[1],(b,den_b,ids),maximum=False)
    return [[(Q(n*scale,d*volt_scale),pair) for n,d,pair in values] for values in bounds]


def direction_survives(previous):
    active_hi = Q(previous['active']['outer'][1][0])
    rest_lo,rest_hi = (Q(v) for v,_ in previous['rest']['outer'])
    return active_hi<rest_lo and rest_hi<0


def evaluate(old, active, rest, clocks, protocol):
    scale = 1 << protocol['root_bits']
    cap = Q(protocol['capped_tail_multiplier'])
    budgets = list(map(Q,protocol['budgets_V']))
    t = Q(protocol['active_window_s'][1])
    margin = t-clocks[-1].stop_upper-cap**2*(t-active.extremes[0][0])
    if margin<=0:
        raise ValueError('positive ordered active gap not supported for all histories')
    ac,am,ah = branch_coordinates(active,clocks,cap,scale)
    rc,rm,rh = branch_coordinates(rest,clocks,cap,scale)
    rows = []
    a = strips(active,ac,budgets,scale,outer=True)
    b = strips(rest,rc,budgets,scale,outer=True)
    for prior,aa,bb,e in zip(old['screens'],a,b,budgets,strict=True):
        if prior['budget_V']!=str(e):
            raise ValueError('parent and new tolerance differ')
        lo,hi = max(aa[0][0],bb[0][0]),min(aa[1][0],bb[1][0])
        direction = direction_survives(prior)
        inherited = prior['status'] in ('ALL_TIMINGS','MIDPOINT_WITNESS')
        if inherited and (lo>hi or direction):
            raise ValueError('inherited witness conflicts with exclusion')
        status = 'INHERITED_COMPATIBLE' if inherited else 'EXCLUDED' if lo>hi or direction else 'UNRESOLVED'
        rows.append({'budget_V':str(e),'parent_status':prior['status'],'parent_slope_mismatch':prior['slope_mismatch'],
                     'status':status,'unbounded_directional_exclusion':direction,
                     'active_outer':aa,'rest_outer':bb,'witness':None})
    for ratio in map(Q,protocol['shared_history_witness_multipliers']):
        open_rows = [row for row in rows if row['status']=='UNRESOLVED']
        if not open_rows:
            break
        x = add(am,scale_by(ah,ratio))
        y = add(rm,scale_by(rh,ratio))
        remaining = [Q(row['budget_V']) for row in open_rows]
        low = strips(active,(x,x),remaining,scale,outer=False)
        high = strips(rest,(y,y),remaining,scale,outer=False)
        for row,aa,bb in zip(open_rows,low,high,strict=True):
            lo,hi = max(aa[0][0],bb[0][0]),min(aa[1][0],bb[1][0])
            if lo<=hi:
                row['status'] = 'HISTORY_WITNESS'
                row['witness'] = {'prior_multiplier':ratio,'shared_voltage_slope':(lo+hi)/2}
    return margin,rows
