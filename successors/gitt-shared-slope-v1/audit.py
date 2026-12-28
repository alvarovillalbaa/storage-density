"""Verify each conclusion from independently parsed samples and interval witnesses."""

from fractions import Fraction as Q
from math import isqrt

from data import source


def require(predicate, label):
    if not predicate:
        raise ValueError(label)


def sqrt_interval(value, bits):
    scale = 1 << bits
    numerator = value.numerator << (2*bits)
    denominator = value.denominator
    lower = isqrt(numerator//denominator)
    return Q(lower,scale), Q(lower+(lower**2*denominator != numerator),scale)


def root_difference(early, late, edge, bits):
    x, y = sqrt_interval(early-edge,bits), sqrt_interval(late-edge,bits)
    return (late-early)/(x[1]+y[1]), (late-early)/(x[0]+y[0])


def gap(branch, first, last, timing, bits):
    on,off = timing
    early,late = sorted((first[1],last[1]))
    lo,hi = root_difference(early,late,on,bits)
    if branch.recovering:
        left,right = root_difference(early,late,off,bits)
        return left-hi,right-lo
    return lo,hi


def certificate(branch, report, budget, bits):
    samples = {row[0]: row for row in branch.samples}
    bounds = []
    for i,(value,ids) in enumerate(report['outer']):
        first,last = [samples[j] for j in ids]
        require((first[1] > last[1]) == branch.recovering and first[1] != last[1], 'support pair order')
        lo = gap(branch,first,last,branch.extremes[0],bits)[0]
        hi = gap(branch,first,last,branch.extremes[1],bits)[1]
        require(0 < lo <= hi,'strict coordinate difference')
        signed_change = last[2]-first[2] + (2*budget if i else -2*budget)
        q = Q(value)
        values = [signed_change/lo,signed_change/hi]
        require(q >= max(values) if i else q <= min(values), 'necessary pair bound')
        bounds.append(q)
    require(len(bounds)==2,'lower and upper supporting pairs')
    point_count = 0
    for key, times in [('all_timing_slope',branch.extremes),('midpoint_slope',(branch.midpoint,))]:
        slope = report[key]
        if slope is not None:
            point_count += check_slope(branch,Q(slope),times,budget,bits)
    return bounds,point_count


def check_slope(branch, slope, timings, budget, bits):
    for on,off in timings:
        spread = []
        for _,time,voltage in branch.samples:
            left,right = sqrt_interval(time-on,bits)
            if branch.recovering:
                lower,upper = sqrt_interval(time-off,bits)
                left,right = left-upper,right-lower
            spread.extend((voltage-slope*left, voltage-slope*right))
        require(max(spread)-min(spread) <= 2*budget, 'witness voltage spread')
    return len(branch.samples)*len(timings)


def run(protocol, study):
    bits = protocol['audit_root_bits']
    inputs = ((metadata,loaded,recovery) for _,_,items in source(protocol,independent=True)
              for metadata,loaded,recovery in items)
    point_checks, supports, roles, screens = 0,0,0,0
    for (metadata,loaded,recovery), report in zip(inputs,study['roles'],strict=True):
        require({k:v for k,v in report.items() if k!='screens'}==metadata,'independent source role')
        roles += 1
        if metadata['status'] != 'EVALUATED':
            require(report['screens']==[],'unavailable role disposition')
            continue
        for e,item in zip(protocol['budgets_V'],report['screens'],strict=True):
            require(e==item['budget_V'],'registered tolerance')
            budget = Q(e)
            active, a_count = certificate(loaded,item['active'],budget,bits)
            rest, b_count = certificate(recovery,item['rest'],budget,bits)
            point_checks += a_count+b_count
            supports += 4
            screens += 1
            status = item['status']
            excluded = max(active[0],rest[0])>min(active[1],rest[1])
            require(excluded==(status=='EXCLUDED'),'necessary intersection status')
            separate = all(item[b]['midpoint_slope'] is not None for b in ('active','rest'))
            require(item['slope_mismatch']==(excluded and separate),'separate midpoint witnesses')
            if status in ('ALL_TIMINGS','MIDPOINT_WITNESS'):
                slope = Q(item['shared_slope'])
                all_times = status=='ALL_TIMINGS'
                for branch in (loaded,recovery):
                    times = branch.extremes if all_times else (branch.midpoint,)
                    point_checks += check_slope(branch,slope,times,budget,bits)
            else:
                require(status in ('EXCLUDED','UNRESOLVED') and item['shared_slope'] is None,'certificate status')
    require(roles==study['counts']['paired_window_roles'] and screens==study['counts']['screen_decisions'],
            'complete independent audit')
    return {'status':'PASS', 'freeze_sha256':study['freeze_sha256'], 'counts':study['counts'],
            'independent_numeric_fields':3*study['counts']['source_rows'], 'audited_support_pairs':supports,
            'audited_voltage_witness_points':point_checks, 'independent_source_roles':roles,
            'arithmetic':'86-bit dyadic root enclosures with independently rationalized support pair gaps'}
