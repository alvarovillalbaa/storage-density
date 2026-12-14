"""Pairwise slope obstructions and exact finite-clock witness search."""

from fractions import Fraction as Q
from itertools import combinations

from source import need, reader
from history import add, pulse_tails, strips


def clip(polygon, a, b, bound):
    """Keep the closed half-plane a*m+b*rho <= bound."""
    if not polygon:
        return []
    result = []
    previous = polygon[-1]
    prev_value = a*previous[0]+b*previous[1]-bound
    for current in polygon:
        value = a*current[0]+b*current[1]-bound
        if (prev_value<0<value) or (value<0<prev_value):
            weight = prev_value/(prev_value-value)
            result.append(tuple(x+weight*(y-x) for x,y in zip(previous,current,strict=True)))
        if value<=0 and (not result or result[-1]!=current):
            result.append(current)
        previous,prev_value = current,value
    if len(result)>1 and result[0]==result[-1]:
        result.pop()
    return result


def pairs(samples):
    for (i,a),(j,b) in combinations(enumerate(samples),2):
        yield i,j,b[1]-a[1],b[2]-a[2]


def necessary_decline(active, prior, budget, scale):
    _, kernel, _ = reader.parent_modules()
    rest_lo,rest_hi = (Q(x) for x,_ in prior['rest']['outer'])
    need(rest_lo<rest_hi<0, 'parent sign and rest lower bound')
    x = kernel.coordinates(active,active.extremes[1],scale)
    rate,i,j,gap = max(((rest_lo*Q(x[j][1]-x[i][0],scale)-dv-2*budget)/dt,i,j,
                        Q(x[j][1]-x[i][0],scale))
                       for i,j,dt,dv in pairs(active.samples))
    need(rate>0, 'strictly positive inherited drift obstruction')
    return {'rate_V_per_s':rate, 'active_support':[active.samples[k][0] for k in (i,j)],
            'isolated_active_gap_upper_sqrt_s':gap,
            'isolated_rest_outer_V_per_sqrt_s':prior['rest']['outer']}


def fit_decline(active, x, rest, y, budget, scale):
    # Rest gaps rise along the stored reversed sample order.
    ((mlo,_),(mhi,_)), = strips(rest,(y,y),(budget,),scale,outer=False)
    if mlo>mhi or mlo>0:
        return None
    mhi = min(mhi,Q(0))
    samples = active.samples
    dt = samples[-1][1]-samples[0][1]
    dv = samples[-1][2]-samples[0][2]
    gap = Q(x[-1][0]-x[0][1],scale)
    ceiling = (max(mlo*gap,mhi*gap)-dv+2*budget)/dt
    if ceiling<0:
        return None
    polygon = [(mlo,Q(0)),(mhi,Q(0)),(mhi,ceiling),(mlo,ceiling)]
    for i,j,dt,dv in pairs(samples):
        dlo = Q(x[j][0]-x[i][1],scale)
        dhi = Q(x[j][1]-x[i][0],scale)
        polygon = clip(polygon,dlo,-dt,dv+2*budget)
        polygon = clip(polygon,-dhi,dt,2*budget-dv)
        if not polygon:
            return None
    m,rho = min(polygon,key=lambda pt:(pt[1],pt[0]))
    intercepts = []
    for branch,coordinates,drift in ((active,x,rho),(rest,y,Q(0))):
        intervals = [(v-m*Q(lo,scale)+drift*t,v-m*Q(hi,scale)+drift*t)
                     for (_,t,v),(lo,hi) in zip(branch.samples,coordinates,strict=True)]
        amin = max(hi for _,hi in intervals)-budget
        amax = min(lo for lo,_ in intervals)+budget
        need(amin<=amax, 'directed witness offsets')
        intercepts.append((amin+amax)/2)
    return {'rate_V_per_s':rho,'shared_slope_V_per_sqrt_s':m,'active_offset_V':intercepts[0],
            'rest_offset_V':intercepts[1]}


def evaluate(protocol, prior, active, rest, clocks, budget):
    _, kernel, _ = reader.parent_modules()
    scale = 1 << protocol['proof_bits']
    lower = necessary_decline(active,prior,budget,scale)
    center = [kernel.coordinates(branch,branch.midpoint,scale) for branch in (active,rest)]
    tails = [pulse_tails(branch,clocks,False,scale) for branch in (active,rest)]
    results = []
    for raw in protocol['finite_history_ratios']:
        ratio = int(raw)
        x,y = (add(base,[(ratio*a,ratio*b) for a,b in tail]) for base,tail in zip(center,tails,strict=True))
        fit = fit_decline(active,x,rest,y,budget,scale)
        need(fit is None or fit['rate_V_per_s']>=lower['rate_V_per_s'], 'finite fit respects universal lower bound')
        results.append({'history_ratio':raw,'witness':fit})
    return lower,results
