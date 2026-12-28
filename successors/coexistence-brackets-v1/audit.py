"""Verify all continuum certificates and reconstruct the finite profile integrals."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache

import record


def rounded(x,y):
    scale = 10**38
    return Q((x*scale).__floor__(),scale), Q((y*scale).__ceil__(),scale)


@lru_cache(None)
def ln(x):
    if x < 1:
        lo,hi = ln(1/x)
        return -hi,-lo
    k = 0
    while x >= 4:
        x /= 4
        k += 1

    def series(v):
        z = (v-1)/(v+1)
        zz, power, value = z*z, z, Q(0)
        for j in range(90):
            value += power/(2*j+1)
            power *= zz
        return 2*value, 2*value+2*power/(181*(1-zz))

    lo,hi = series(x)
    a,b = series(Q(4))
    return rounded(lo+k*a,hi+k*b)


def atan(x):
    base = sum((-1)**j*x**(2*j+1)/(2*j+1) for j in range(80))
    return base,base+x**161/161


def pi():
    a,b = atan(Q(1,2)),atan(Q(1,3))
    return rounded(4*(a[0]+b[0]),4*(a[1]+b[1]))


@lru_cache(None)
def entropy_integral(a,b):
    """The average of t log(t) along a segment, with endpoint limits."""
    if a == b:
        return tuple(a*x for x in ln(a)) if a else (Q(0),Q(0))
    a,b = sorted((a,b))
    right = [b*b*v for v in ln(b)]
    left = [a*a*v for v in ln(a)] if a else (Q(0),Q(0))
    return tuple((v-left[1-k])/(2*(b-a))-(a+b)/4 for k,v in enumerate(right))


def bulk(w,a,b):
    mix = w*((a+b)/2-(a*a+a*b+b*b)/3)
    return tuple(a+b+mix for a,b in zip(entropy_integral(a,b),entropy_integral(1-a,1-b),strict=True))


def integrals(w, m, xs, cs):
    need = record.need
    need(xs[0] == 0 and xs[-1] == 1 and all(a<b for a,b in zip(xs,xs[1:])), 'audit ordered mesh')
    need(all(0<=v<=1 for v in cs), 'audit admissible composition')
    mass = sum((xs[j+1]-xs[j])*(cs[j]+(cs[j+1]-cs[j])/2) for j in range(len(xs)-1))
    need(mass == m, 'audit exact inventory')
    lengths = [b-a for a,b in zip(xs,xs[1:])]
    slopes = [(b-a)/h for a,b,h in zip(cs,cs[1:],lengths)]
    derivative = sum(h*s*s for h,s in zip(lengths,slopes,strict=True))
    terms = [bulk(w,a,b) for a,b in zip(cs,cs[1:])]
    center = bulk(w,m,m)
    return [sum(h*v[j] for h,v in zip(lengths,terms,strict=True))-center[1-j] for j in (0,1)],derivative


def contains(recorded, actual, message):
    a,b = map(Q,recorded)
    record.need(a <= actual[0] <= actual[1] <= b,message)


def bound_pair(cell, a, b, knots, p):
    need = record.need
    w,m,top = map(Q,(cell['interaction'],cell['lower_mean'],cell['upper']))
    keys = [a['view_id'],b['view_id']]
    need(cell['views'] == keys and w == Q(a['w']) == Q(b['w']) and m == Q(a['mean']) == 1-Q(b['mean']),
         'complementary identities')
    need(cell['knots_sha256'] == record.digest(knots) and len(knots) <= p['profile_budget'], 'frozen witness identity')
    scale = 10**p['upper_decimal_places']
    need((top*scale).denominator == 1 and top > 0, 'exact upper grid and positivity')
    kappa = tuple(2*v/(1-2*m) for v in ln((1-m)/m))
    contains(cell['kappa_enclosure'],kappa,'audit entropy coefficient')
    ka,kb = map(Q,cell['kappa_enclosure'])
    unable = max(2*w-ka-top,Q(0))
    d = 1/(m*(1-m))-kb
    x,y = d-2*unable,3*top-3*unable
    need(x > 0 and y-4*unable**2/x > 0, 'strict Schur complement')
    need([x,y,x*y-4*unable**2] == list(map(Q,cell['positive_form_diagonals_and_determinant'])),
         'reported quadratic form margins')
    lower = cell['lower_witness']
    certificate = Q(lower['lower'])
    need(certificate > 0 and (certificate*scale).denominator == 1, 'exact lower grid and positivity')
    xs,cs = (list(map(Q,items)) for items in zip(*knots,strict=True))
    pl,ph = pi()
    b_intervals = []
    for goal, profile in ((m,cs),(1-m,[1-c for c in cs])):
        bulk_gap, derivative = integrals(w,goal,xs,profile)
        need(derivative == Q(lower['derivative_integral']) and derivative > 0 and bulk_gap[1] < 0,
             'audit gradient integral and negative bulk')
        contains(lower['bulk_excess_interval'],bulk_gap,'audit integrated bulk enclosure')
        thresholds = [-2*pl**2*bulk_gap[1]/derivative,-2*ph**2*bulk_gap[0]/derivative]
        contains(lower['profile_zero_stiffness_interval'],thresholds,'audit profile threshold enclosure')
        need(certificate < thresholds[0], 'strict profile witness at lower stiffness')
        b_intervals.append(thresholds)
    need(b_intervals[0] == b_intervals[1], 'exact reflected witness in independent arithmetic')
    ar,br = [tuple(map(Q,v['inherited_interval'])) for v in (a,b)]
    inherited = max(ar[0],br[0]),min(ar[1],br[1])
    refined = max(inherited[0],certificate),min(inherited[1],top)
    need(list(inherited) == list(map(Q,cell['prior_common_interval'])) and
         list(refined) == list(map(Q,cell['refined_interval'])) and refined[0] < refined[1], 'interval intersection')
    return refined


def verify(result, p, pin, study_sha):
    need = record.need
    views, grid, guards, pairs = record.source(p)
    proposals = record.load(record.HERE/'proposals.json')['profiles']
    need(result['status'] == 'PASS' and result['version'] == record.VERSION and result['freeze_sha256'] == pin and
         result['source_pins'] == record.PINS and result['units'] == p['units'] and result['limits'] == p['limits'] and
         result['physical_validation'] is False and result['new_measurements'] == 0 and
         result['operating_authority'] == 'none', 'source and scope')
    intervals, targets, old_intervals = {}, {}, {}
    raised = lowered = 0
    need(set(proposals) == {a['view_id'] for a,_ in pairs},'complete proposals')
    for cell,(a,b) in zip(result['pairs'],pairs,strict=True):
        knots = proposals[a['view_id']]['knots']
        interval = bound_pair(cell,a,b,knots,p)
        low,high = map(Q,cell['prior_common_interval'])
        raised += interval[0] > low
        lowered += interval[1] < high
        for key in cell['views']:
            intervals[key],targets[key] = interval,a['view_id']
    need(len(intervals) == p['coexistence_roles'], 'complete paired certificates')
    for actual,reference in zip(result['views'],views,strict=True):
        key = reference['view_id']
        need(actual['pair_lower_mean_view'] == targets.get(key) and
             all(actual[field] == value for field,value in reference.items()),'inherited view identity')
        old = tuple(map(Q,reference['inherited_interval']))
        need(tuple(map(Q,actual['critical_interval'])) == intervals.get(key,old), 'verified view interval')
        old_intervals[key] = old
    inside, changed = Counter(),Counter()
    for row,old in zip(result['grid'],grid,strict=True):
        key,case = old['view_id'],old['case_id']
        b = Q(old['b'])
        need(all(row[k] == old[k] for k in ('case_id','view_id','b','parent_status')) and
             row['source_grid_sha256'] == record.digest(old) and
             row['prior_coupled_global_gate'] == old['coupled_global_gate'] and
             row['prior_exact_uniform'] == (guards[case]['uniform_unique'] if case in guards else None),
             'inherited grid role')
        if key in intervals:
            def relation(bounds):
                low,high = bounds
                return 'STRICTLY_ABOVE' if high<b else 'STRICTLY_BELOW' if low>b else 'ON_OR_INSIDE'
            earlier,later = relation(old_intervals[key]),relation(intervals[key])
            inside[later] += 1
            if earlier != later:
                changed[later] += 1
            need(row['prior_relation'] == earlier and row['refined_relation'] == later,'verified grid relation')
        else:
            need(row['prior_relation'] is row['refined_relation'] is None,'unaffected grid role')
    counted = {'views':len(views),'grid_roles':len(grid),'complementary_pairs':len(pairs),
               'coexistence_roles':len(intervals),'profile_segments':sum(len(v['knots'])-1 for v in proposals.values()),
               'strictly_raised_lower_pairs':raised,'strictly_lowered_upper_pairs':lowered,
               'refined_grid_relations':dict(inside),'new_grid_relations':dict(changed)}
    need(counted == result['counts'],'independent aggregate')
    return {'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'counts':counted,
            'exact_mass_profiles_checked':2*len(pairs),'strict_continuum_certificates':len(intervals),
            'primary_math_imported':False,'physical_validation':False}
