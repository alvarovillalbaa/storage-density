"""Independently evaluate the supporting root-time inequalities from raw rows."""

from fractions import Fraction as Q
from math import ceil, floor

from reader import parent_modules, source


def require(condition,message):
    if not condition:
        raise ValueError(message)


def tail_change(clocks, early, late, bits):
    _,_,audit = parent_modules()
    scale = 1 << bits
    lower = upper = 0
    for clock in clocks:
        a,b = clock.start_lower,clock.stop_upper
        left,right = (Q(0),Q(0)) if a is None else audit.root_difference(early,late,a,bits)
        ll,uu = audit.root_difference(early,late,b,bits)
        lower += floor((ll-right)*scale)
        upper += ceil((uu-left)*scale)
    return Q(lower,scale),Q(upper,scale)


def bounds(branch, report, budget, cap, clocks, bits):
    _,_,audit = parent_modules()
    by_id = {row[0]: (i,row) for i,row in enumerate(branch.samples)}
    values = []
    for i,(record,support) in enumerate(report):
        first,left = by_id[support[0]]
        last,right = by_id[support[1]]
        require(first<last,'provenance of supporting rows')
        t1,t2 = sorted((left[1],right[1]))
        contribution = tail_change(clocks,t1,t2,bits)[1]
        lo = audit.gap(branch,left,right,branch.extremes[0],bits)[0]
        hi = audit.gap(branch,left,right,branch.extremes[1],bits)[1]
        if branch.recovering:
            hi += cap*contribution
        else:
            lo -= cap*contribution
        require(0<lo<=hi,'support gap is positive')
        change = right[2]-left[2]+(2*budget if i else -2*budget)
        q = Q(record)
        require(q>=max(change/lo,change/hi) if i else q<=min(change/lo,change/hi),'conservative slope support')
        values.append(q)
    require(len(values)==2,'both slope supports')
    return values


def witness(branch, clocks, ratio, slope, budget,bits):
    _,_,audit = parent_modules()
    a,b = branch.midpoint
    centered = []
    for _,t,value in branch.samples:
        low,high = audit.sqrt_interval(t-a,bits)
        if branch.recovering:
            v,w = audit.sqrt_interval(t-b,bits)
            low,high = low-w,high-v
        for clock in clocks:
            origin = clock.start_upper if clock.start_lower is None else (clock.start_lower+clock.start_upper)/2
            ending = (clock.stop_lower+clock.stop_upper)/2
            ell,upper = audit.sqrt_interval(t-origin,bits)
            stop_lo,stop_hi = audit.sqrt_interval(t-ending,bits)
            low += ratio*(ell-stop_hi)
            high += ratio*(upper-stop_lo)
        centered.extend((value-slope*low,value-slope*high))
    require(max(centered)-min(centered)<=2*budget,'finite shared witness spread')
    return len(branch.samples)


def run(protocol, result):
    _,_,audit = parent_modules()
    bits = protocol['audit_bits']
    cap = Q(protocol['capped_tail_multiplier'])
    permitted = set(map(Q,protocol['shared_history_witness_multipliers']))
    metrics = {'support_pairs':0,'directional_parent_pairs':0,'voltage_witness_points':0}
    checked = 0
    for (_,_,old,active,rest,clocks),card in zip(source(independent=True),result['roles'],strict=True):
        meta = {k:v for k,v in old.items() if k!='screens'}
        require({k:card[k] for k in meta}==meta,'every source role disposition')
        require(card['preceding_pulses']==len(clocks),'complete preceding history')
        if active is None:
            require(card['screens']==[] and card['coordinate_margin_s'] is None,'unavailable source role')
            continue
        upper = Q(protocol['active_window_s'][1])
        margin = (1-cap**2)*upper-clocks[-1].stop_upper+cap**2*active.extremes[0][0]
        require(margin==Q(card['coordinate_margin_s']) and margin>0,'measured clock sign bound')
        for prior,child in zip(old['screens'],card['screens'],strict=True):
            budget = Q(prior['budget_V'])
            require(Q(child['budget_V'])==budget and prior['status']==child['parent_status'] and
                    prior['slope_mismatch']==child['parent_slope_mismatch'],'same isolated decision role')
            a = bounds(active,child['active_outer'],budget,cap,clocks,bits)
            r = bounds(rest,child['rest_outer'],budget,cap,clocks,bits)
            metrics['support_pairs'] += 4
            pa = Q(prior['active']['outer'][1][0])
            pr,p_upper = (Q(v) for v,_ in prior['rest']['outer'])
            uncapped = p_upper<0 and pr>pa
            require(uncapped==child['unbounded_directional_exclusion'],'amplitude-independent exclusion direction')
            if uncapped:
                for branch,key in ((active,'active'),(rest,'rest')):
                    dual = {'outer':prior[key]['outer'],'all_timing_slope':None,'midpoint_slope':None}
                    audit.certificate(branch,dual,budget,bits)
                    metrics['directional_parent_pairs'] += 2
            refuted = max(a[0],r[0])>min(a[1],r[1]) or uncapped
            shared = prior['status'] in ('ALL_TIMINGS','MIDPOINT_WITNESS')
            expected = ('INHERITED_COMPATIBLE' if shared else 'EXCLUDED' if refuted else
                        'HISTORY_WITNESS' if child['witness'] is not None else 'UNRESOLVED')
            require(not (shared and refuted) and child['status']==expected,'expected decision and nesting')
            if expected=='HISTORY_WITNESS':
                point = child['witness']
                lam,m = Q(point['prior_multiplier']),Q(point['shared_voltage_slope'])
                require(lam in permitted and 0<lam<=cap,'admitted witness amplitude')
                for branch in (active,rest):
                    metrics['voltage_witness_points'] += witness(branch,clocks,lam,m,budget,bits)
            else:
                require(child['witness'] is None,'unexpected witness')
            checked += 1
    require(checked==result['counts']['budget_decisions'],'complete independent matrix')
    return {'status':'PASS','freeze_sha256':result['freeze_sha256'],'counts':result['counts'],**metrics,
            'source_fields_reopened':3*result['counts']['source_rows'],'shared_history_scope':'nonnegative'}
