"""Independently reconstruct slope supports and check realizable endpoints."""

from fractions import Fraction as Q

from projection_source import history_bounds, need, reader, source_terms


def columns(active,rest,clocks,bits):
    _,_,audit = reader.parent_modules()
    return {key:source_terms(branch,[s[1] for s in branch.samples],clocks,audit,bits)
            for key,branch in (('active',active),('rest',rest))}


def feasible(samples,coordinates,budget,point,rate=None):
    m,h = point
    interval = None
    for (_,time,voltage),(x,y) in zip(samples,coordinates,strict=True):
        lower = voltage+m*x[1]+h*y[1]-budget
        upper = voltage+m*x[0]+h*y[0]+budget
        if interval is not None:
            previous,low,high = interval
            fall = rate*(time-previous) if rate is not None else Q(0)
            need(fall>=0,'chronological active reachability')
            lower,upper = max(lower,low-fall),min(upper,high)
        if lower>upper:
            return False
        interval = time,lower,upper
    return interval is not None


def supporting_row(label,box,ratios,branches,coords,budget,cap):
    branch,i,j = label
    if branch=='domain':
        lo,hi = box
        a,b = map(Q,ratios)
        need(0<=i<4 and j==0,'known slope or history bound')
        return ((-1,0,-lo),(1,0,hi),(a,-1,0),(-b,1,0))[i]
    need(branch in branches,'known measured branch')
    samples = branches[branch].samples
    need(0<=i<len(samples) and 0<=j<len(samples),'valid supporting row indices')
    first,last = samples[i],samples[j]
    elapsed = max(first[1]-last[1],Q(0)) if branch=='active' else Q(0)
    need(cap is not None or elapsed==0,'uncapped proof cannot use any peak-rate row')
    terms = [q[0]-p[1] for p,q in zip(coords[branch][i],coords[branch][j],strict=True)]
    return (*terms,2*budget+first[2]-last[2]+elapsed*(cap or 0))


def audit_case(protocol,p,prior,active,rest,clocks,budget,families):
    bits = protocol['audit_bits']
    cap_ratio = Q(protocol['history_multiplier_intervals'][-1][-1])
    lo,hi = history_bounds(rest,prior,budget,cap_ratio,clocks,bits)
    box = -hi,-lo
    branches = {'active':active,'rest':rest}
    proof = columns(active,rest,clocks,protocol['proof_bits'])
    fine = columns(active,rest,clocks,bits)
    gap = Q(p['max_projection_endpoint_gap_V_per_sqrt_s'])
    for family in families:
        a,b = map(Q,family['ratios'])
        for card in family['projections']:
            cap = card['rate_cap_V_per_s']
            for sense,row in zip((-1,1),card['endpoints'],strict=True):
                m,h = row['point_V_per_sqrt_s']
                rate = row['witness_peak_rate_V_per_s']
                outside = row['outer_slope_V_per_sqrt_s']
                need(box[0]<=m<=box[1] and a*m<=h<=b*m and 0<=rate and (cap is None or rate<=cap),
                     'witness inside admitted slope, history and rate bounds')
                need(feasible(active.samples,fine['active'],budget,(m,h),rate) and
                     feasible(rest.samples,fine['rest'],budget,(m,h)), 'independent offset reachability')
                rows = row['support']
                need(1<=len(rows)<=2 and len({tuple(label) for label,_ in rows})==len(rows),'short distinct support')
                sums = [Q(0)]*3
                for label,weight in rows:
                    need(weight>0,'nonnegative support combination')
                    coefficients = supporting_row(label,box,family['ratios'],branches,proof,budget,cap)
                    sums = [total+weight*value for total,value in zip(sums,coefficients,strict=True)]
                outward = sense*(outside-m)
                need(sums==[sense,0,sense*outside] and 0<=outward<=gap,
                     'normalized outward bound and registered endpoint precision')
    return 2*sum(len(f['projections']) for f in families)*(len(active.samples)+len(rest.samples))
