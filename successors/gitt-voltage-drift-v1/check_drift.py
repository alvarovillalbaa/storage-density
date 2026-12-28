"""Check each necessary rate and every fitted observation with independent roots."""

from fractions import Fraction as Q

from source import cohorts, need, reader


def check_lower(meta, prior, active, rest, lower, bits):
    _,_,audit = reader.parent_modules()
    epsilon = Q(meta['budget_V'])
    need(lower['isolated_rest_outer_V_per_sqrt_s']==prior['rest']['outer'], 'original rest supporting pairs')
    bounds,_ = audit.certificate(rest,{'outer':prior['rest']['outer'],'all_timing_slope':None,'midpoint_slope':None},
                                 epsilon,bits)
    rest_lo,rest_hi = bounds
    need(rest_lo<rest_hi<0, 'negative history slope and inherited lower bound')
    samples = {i:(i,t,v) for i,t,v in active.samples}
    a,b = [samples[i] for i in lower['active_support']]
    need(a[1]<b[1], 'active chronological support')
    independent_gap = audit.gap(active,a,b,active.extremes[1],bits)[1]
    claimed_gap = Q(lower['isolated_active_gap_upper_sqrt_s'])
    need(0<independent_gap<=claimed_gap, 'rigorous latest-onset active gap')
    exact_rate = (rest_lo*claimed_gap-(b[2]-a[2])-2*epsilon)/(b[1]-a[1])
    need(exact_rate==Q(lower['rate_V_per_s'])>0, 'necessary decline for arbitrary nonnegative history')


def observed_coordinate(branch, clocks, time, ratio, bits):
    _,_,audit = reader.parent_modules()
    sqrt = audit.sqrt_interval
    onset, stop = branch.midpoint
    lo,hi = sqrt(time-onset,bits)
    if branch.recovering:
        off_lo,off_hi = sqrt(time-stop,bits)
        lo,hi = lo-off_hi,hi-off_lo
    if ratio:
        for past in clocks:
            onset = past.start_upper if past.start_lower is None else (past.start_lower+past.start_upper)/2
            stop = (past.stop_lower+past.stop_upper)/2
            on_lo,on_hi = sqrt(time-onset,bits)
            off_lo,off_hi = sqrt(time-stop,bits)
            lo += ratio*(on_lo-off_hi)
            hi += ratio*(on_hi-off_lo)
    return lo,hi


def check_witness(meta, active, rest, clocks, row, bits):
    point = row['witness']
    if point is None:
        return 0
    ratio = Q(row['history_ratio'])
    slope,rho = (Q(point[k]) for k in ('shared_slope_V_per_sqrt_s','rate_V_per_s'))
    need(slope<0 and rho>=0, 'allowed common slope and decline')
    epsilon = Q(meta['budget_V'])
    for branch,offset,drift in ((active,Q(point['active_offset_V']),rho),(rest,Q(point['rest_offset_V']),Q(0))):
        for _,time,measured in branch.samples:
            lo,hi = observed_coordinate(branch,clocks,time,ratio,bits)
            values = [offset+slope*x-drift*time for x in (lo,hi)]
            need(all(abs(v-measured)<=epsilon for v in values),'samplewise certified voltage residual')
    return len(active.samples)+len(rest.samples)


def audit(protocol, result):
    points = 0
    decisions = 0
    for (meta,prior,active,rest,clocks), row in zip(cohorts(protocol,independent=True),result['rows'],strict=True):
        need(all(row[k]==v for k,v in meta.items()), 'independently parsed original decision')
        check_lower(meta,prior,active,rest,row['necessary'],protocol['audit_bits'])
        need([p['history_ratio'] for p in row['midpoint_fits']]==protocol['finite_history_ratios'], 'frozen finite histories')
        for point in row['midpoint_fits']:
            points += check_witness(meta,active,rest,clocks,point,protocol['audit_bits'])
        declines = [p['witness']['rate_V_per_s'] for p in row['midpoint_fits'] if p['witness'] is not None]
        need(row['finite_rate_upper_V_per_s']==min(declines,default=None), 'best verified finite rate')
        decisions += 1
    return {'status':'PASS','freeze_sha256':result['freeze_sha256'],'counts':result['counts'],
            'source_fields_reopened':3*176320,'support_pairs':3*decisions,'finite_witness_points':points,
            'certified_scope':'universal lower bounds and individual finite upper witnesses'}
