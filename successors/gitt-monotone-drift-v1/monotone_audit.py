"""Check supporting half-planes and read back every fitted voltage independently."""

from fractions import Fraction as Q
from itertools import combinations, pairwise

from monotone_source import cases, need, reader, tail_change


def source_terms(branch, times, histories, audit, bits):
    def roots(time, timing):
        return audit.sqrt_interval(time-timing,bits)

    def subtract(a,b):
        return (a[0]-b[1],a[1]-b[0])

    onset, stop = branch.midpoint
    columns = []
    for time in times:
        x = roots(time,onset)
        if branch.recovering:
            x = subtract(x,roots(time,stop))
        tails = []
        for h in histories:
            on = h.start_upper if h.start_lower is None else (h.start_lower+h.start_upper)/2
            off = (h.stop_lower+h.stop_upper)/2
            tails.append(subtract(roots(time,on),roots(time,off)))
        columns.append((x,tuple(sum(values,Q(0)) for values in zip(*tails)) if tails else (Q(0),Q(0))))
    return columns


def independent_empty(rows):
    # A nonempty bounded polytope has a vertex at two independent tight lines.
    for (a,b,c),(d,e,f) in combinations(rows,2):
        delta = a*e-b*d
        if delta:
            x,y = (c*e-b*f)/delta,(a*f-c*d)/delta
            if all(j*x+k*y<=rhs for j,k,rhs in rows):
                return False
    return True


def exclusion(active, rest, clocks, budget, box, ratios, supports, rate, audit, bits):
    a,b = map(Q,ratios)
    lo,hi = box
    constraints = [(-1,0,-lo),(1,0,hi),(a,-1,0),(-b,1,0)]
    need(1<=len(supports)<=3 and len({tuple(s) for s in supports})==len(supports), 'short unique supports')
    for name,i,j in supports:
        need(name in ('active','rest'),'known branch')
        branch = active if name=='active' else rest
        need(0<=i<len(branch.samples) and 0<=j<len(branch.samples),'valid support index')
        t1,v1 = branch.samples[i][1:]
        t2,v2 = branch.samples[j][1:]
        row1,row2 = source_terms(branch,(t1,t2),clocks,audit,bits)
        gain = t1-t2 if name=='active' and t1>t2 else Q(0)
        need(rate is not None or gain==0,'uncapped exclusion uses only no-rise or rest')
        k,l = (two[0]-one[1] for one,two in zip(row1,row2,strict=True))
        constraints.append((k,l,2*budget+v1-v2+(rate or 0)*gain))
    need(independent_empty(constraints),'independent vertex exclusion')


def verify_trajectory(active, rest, clocks, budget, box, result, audit, bits):
    a,b = map(Q,result['ratios'])
    rate = Q(result['rate_upper_V_per_s'])
    witness = result['witness']
    magnitude,weight = (Q(witness[k]) for k in ('slope_magnitude_V_per_sqrt_s','history_weight_V_per_sqrt_s'))
    need(box[0]<=magnitude<=box[1] and a*magnitude<=weight<=b*magnitude and rate>=0, 'admitted parameters')
    decline = list(map(Q,witness['active_decline_V']))
    need(len(decline)==len(active.samples) and decline[0]==0, 'active path complete and anchored')
    for ((_,first,_),d0),((_,last,_),d1) in pairwise(zip(active.samples,decline,strict=True)):
        need(0<=d1-d0<=rate*(last-first),'piecewise linear bounded decline')
    for branch,offset,declines in ((active,'active_offset_V',decline),(rest,'rest_offset_V',[Q(0)]*len(rest.samples))):
        times = [t for _,t,_ in branch.samples]
        columns = source_terms(branch,times,clocks,audit,bits)
        for (_,_,measured),drop,(current,previous) in zip(branch.samples,declines,columns,strict=True):
            volts = [Q(witness[offset])-drop-magnitude*x-weight*h for x,h in zip(current,previous,strict=True)]
            need(all(abs(voltage-measured)<=budget for voltage in volts),'every measured voltage within tolerance')
    return len(active.samples)+len(rest.samples)


def audit_study(protocol, study):
    _,_,source_audit = reader.parent_modules()
    bits = protocol['audit_bits']
    counts = {'decisions':0,'voltage_points':0,'exclusion_certificates':0,'rate_certificates':0,'clock_box_certificates':0}
    for (meta,prior,active,rest,clocks,recorded),row in zip(cases(protocol,independent=True),study['rows'],strict=True):
        need(all(row[k]==v for k,v in meta.items()),'independent measured cohort')
        budget = Q(row['budget_V'])
        rest_strip = {'outer':prior['rest']['outer'],'all_timing_slope':None,'midpoint_slope':None}
        (lo,hi),_ = source_audit.certificate(rest,rest_strip,budget,bits)
        box = (-hi,-lo)
        need([f['ratios'] for f in row['fits']]==protocol['history_multiplier_intervals'],'exact family matrix')
        need(row['source_without_fit']==(recorded['finite_rate_upper_V_per_s'] is None),'earlier fit identity')
        for fit in row['fits']:
            status = fit['status']
            if status=='COMPATIBLE':
                lower,upper = (Q(fit[k]) for k in ('rate_lower_V_per_s','rate_upper_V_per_s'))
                need(0<=lower<=upper and upper-lower<=Q(protocol['rate_bracket_tick_V_per_s'])*
                     protocol['maximum_bracket_ticks'],'declared peak rate resolution')
                counts['voltage_points'] += verify_trajectory(active,rest,clocks,budget,box,fit,source_audit,bits)
                if lower or fit['lower_supports']:
                    exclusion(active,rest,clocks,budget,box,fit['ratios'],fit['lower_supports'],
                              lower,source_audit,protocol['proof_bits'])
                    counts['rate_certificates'] += 1
            elif status=='EXCLUDED':
                exclusion(active,rest,clocks,budget,box,fit['ratios'],fit['supports'],
                          None,source_audit,protocol['proof_bits'])
                counts['exclusion_certificates'] += 1
            else:
                need(status=='UNRESOLVED_ROUNDING','typed open decision')
        record = row['capped_clock_exclusion']
        if record is not None:
            i,j = record['active_support']
            need(0<=i<j<len(active.samples) and row['fits'][-1]['status']=='EXCLUDED','clock scope')
            first,last = active.samples[i],active.samples[j]
            cap = Q(protocol['history_multiplier_intervals'][-1][-1])
            independent = (source_audit.gap(active,first,last,active.extremes[0],bits)[0]-
                           cap*tail_change(clocks,first[1],last[1],bits)[1])
            claimed = Q(record['capped_active_gap_minimum_sqrt_s'])
            limit = max(-m*claimed for m in box)
            need(independent>=claimed and last[2]-first[2]-2*budget-limit==Q(record['margin_V'])>0,
                 'whole clock and independent amplitude box bound')
            counts['clock_box_certificates'] += 1
        counts['decisions'] += 1
    return {'status':'PASS','freeze_sha256':study['freeze_sha256'],'counts':study['counts'],'checks':counts}
