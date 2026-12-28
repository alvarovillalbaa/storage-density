"""Check the continuous covers and primal strips without the affine fitter."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt

import record


@lru_cache(maxsize=52000)
def root(v):
    scale = 1<<80
    n,d = v.numerator,v.denominator
    a = isqrt(n*d*scale*scale)//d
    lo,hi = Q(a,scale),Q(a+1,scale)
    record.need(lo*lo<=v<hi*hi,'independent root enclosure')
    return lo,lo if lo*lo==v else hi


def lower(triple,delta,points,square):
    if triple is None:
        return Q(0)
    i,j,k,sign = triple
    record.need(i<j<k and type(sign) is int and sign in (-1,1),'ordered signed triple')
    a,x = points[i]
    b,y = points[j]
    c,z = points[k]
    if square:
        u,v,w = (root(t+delta) for t in (a,b,c))
        fraction = (b-a)/(c-a)
        rr = fraction*(w[0]+u[0])/(v[1]+u[1]),fraction*(w[1]+u[1])/(v[0]+u[0])
    else:
        rr = [(b-a)/(c-a)]
    return max(0,min(sign*(y-x+r*(x-z))/2 for r in rr))


def verify_fixed(row,points,square):
    need = record.need
    t,a,b = (Q(row[n]) for n in ('delta_s','offset_V','slope'))
    lo,hi = map(Q,row['error_interval_V'])
    need(t>=0 and 0<=lo<=hi,'valid strip and error interval')
    need(lo<=lower(row['triple'],t,points,square),'verified signed-support lower bound')
    primal = []
    for i,(time,v) in points.items():
        x = root(time+t) if square else (time,time)
        primal.append((max(abs(a+b*r-v) for r in x),i))
    observed,id_at_max = max(primal,key=lambda v:(v[0],-v[1]))
    need(observed<=hi and row['worst_source_row'] in points,'every source point is in the upper strip')
    if not square:
        need(lo==hi==observed and id_at_max==row['worst_source_row'],'exact affine residual and support')
    else:
        need(hi-delta_residual(points,row['worst_source_row'],a,b,t) <= Q(1,10**12),'source strip support')
    return lo,hi


def delta_residual(points,i,a,b,delta):
    t,v = points[i]
    x,y = (a+b*r-v for r in root(t+delta))
    return Q(0) if min(x,y)<=0<=max(x,y) else min(abs(x),abs(y))


def verify_onset(fit,delta,points,p):
    need = record.need
    need(fit['status']=='ENCLOSED' and tuple(map(Q,fit['domain_s']))==(0,delta),'complete onset domain')
    lead = fit['attaining_upper']
    need(0<=Q(lead['delta_s'])<=delta,'upper witness belongs to onset domain')
    _,opt_hi = verify_fixed(lead,points,True)
    floors,end = [],Q(0)
    for a,b,triple,claimed in fit['cover']:
        lo,hi,bound = Q(a),Q(b),Q(claimed)
        need(lo==end and lo<hi<=delta,'contiguous whole-onset cover')
        if triple is None:
            oracle = Q(0)
        else:
            # The signed sag is monotone; the smaller endpoint bounds the whole cell.
            oracle = min(lower(triple,lo,points,True),lower(triple,hi,points,True))
        need(0<=bound<=oracle,'certified all-onset lower bound')
        floors.append(bound)
        end = hi
    result = tuple(map(Q,fit['error_interval_V']))
    need(end==delta and result==(min(floors),opt_hi) and
         0<=result[1]-result[0]<=Q(p['maximum_optimum_width_V']),'global optimum width and cover')
    return result


def check_window(got, name, cutoff, active, delta, p):
    need = record.need
    start = active[0][1]
    first,last = [None if s is None else Q(s) for s in cutoff]
    found = [r for r in active if first<=r[1]-start and (last is None or r[1]-start<=last)]
    need(got['window']==name and got['available_samples']==len(found),'same literal window')
    incomplete = len(found)<3 or (last is not None and active[-1][1]-start<last)
    if incomplete:
        need(got['status']=='WINDOW_NOT_COVERED' and len(got)==3,'explicit unavailable window')
        return None
    currents = [i for _,_,i,_ in found]
    stable = all(abs(i+1)<=Q(p['literal_current_near_minus_one_tolerance_A']) for i in currents)
    need(got['status']=='EVALUATED' and got['source_rows']==[found[0][0],found[-1][0]] and
         got['literal_minus_one_A_plateau'] is stable and
         list(map(Q,got['current_range_A']))==[min(currents),max(currents)],'original current and sample scope')
    points = {j:(t-start,v) for j,t,_,v in found}
    initial = {}
    for kind in ('linear_time','sqrt_first_sample'):
        need(Q(got[kind]['delta_s'])==0,'fixed first-active clock')
        initial[kind] = verify_fixed(got[kind],points,kind=='sqrt_first_sample')
    matched = got['sqrt_onset_bracket']
    winner = None
    if delta is None:
        need(matched=={'status':'NO_PRECEDING_NONACTIVE_SAMPLE'},'first active pulse has no onset bracket')
        need(got['timing_improvement_interval_V'] is None,'no timing effect without bracket')
    else:
        initial['sqrt_onset_bracket'] = verify_onset(matched,delta,points,p)
        a,b = initial['sqrt_onset_bracket']
        c,d = initial['sqrt_first_sample']
        need(list(map(Q,got['timing_improvement_interval_V']))==[max(0,c-b),d-a],'valid timing improvement enclosure')
        e,f = initial['linear_time']
        if b<e:
            winner = 'SQRT_LOWER_ERROR'
        elif f<a:
            winner = 'LINEAR_LOWER_ERROR'
        else:
            winner = 'EXACT_TIE' if a==b==e==f else 'OVERLAP'
    need(got['sqrt_vs_linear']==winner,'interval comparison')
    for kind,(a,b) in initial.items():
        expected = []
        for limit in map(Q,p['screen_budgets_V']):
            expected.append('COMPATIBLE' if b<=limit else 'EXCLUDED' if a>limit else 'UNRESOLVED_AT_BOUND')
        need(got['screens'][kind]==expected,'window budget verdicts')
    need(got['screens'].keys()==initial.keys(),'complete budget roles')
    return len(found),winner


def run(study,pin,p,study_sha):
    need = record.need
    need(all(record.encoded(study[k])==record.encoded(v) for k,v in record.header(pin,p).items()),
         'same accepted study scope')
    pulses = iter(study['pulses'])
    manifest = []
    counts = Counter()
    outcomes = Counter()
    for minutes,rows,active_total in record.source(p,independent=True):
        selected = [r[0] for r in rows if abs(r[2])>=Q(p['active_abs_current_min_A'])]
        closure = [j for j in selected if j+1==len(rows) or abs(rows[j+1][2])<Q(p['active_abs_current_min_A'])]
        starts = [i for i in selected if i==0 or abs(rows[i-1][2])<Q(p['active_abs_current_min_A'])]
        need(len(selected)==active_total and len(starts)==len(closure)==p['source_pulses_per_label'],'independent pulse boundaries')
        for k,(i,j) in enumerate(zip(starts,closure,strict=True),1):
            c = next(pulses)
            origin = rows[i][1]
            dt = origin-rows[i-1][1] if i else None
            need(c['rest_label_min']==minutes and c['pulse']==k and
                 (c['source_first'],c['source_last'],c['active_samples'])==(i,j,j-i+1) and
                 Q(c['first_active_time_s'])==origin and Q(c['duration_s'])==rows[j][1]-origin and
                 (Q(c['delta_upper_s']) if c['delta_upper_s'] is not None else None)==dt and
                 c['prior_nonactive_source_row']==(i-1 if i else None),'same retained pulse')
            for got,(name,cutoff) in zip(c['windows'],p['windows_s_from_first_active'].items(),strict=True):
                answer = check_window(got,name,cutoff,rows[i:j+1],dt,p)
                counts['windows'] += 1
                if answer:
                    n,winner = answer
                    counts['evaluated_windows'] += 1
                    counts['fixed_window_point_checks'] += 2*n
                    if winner is None:
                        counts['onset_no_prior_windows'] += 1
                    else:
                        outcomes[winner] += 1
                        counts['onset_enclosed_windows'] += 1
                        counts['onset_window_point_checks'] += n
                        counts['onset_cover_cells'] += len(got['sqrt_onset_bracket']['cover'])
            counts['pulses'] += 1
        counts['traces'] += 1
        counts['source_rows'] += len(rows)
        counts['active_rows'] += active_total
        manifest.append({'rest_label_min':minutes,'source_rows':len(rows),'active_rows':active_total,'pulses':len(starts)})
    full = {**counts,'matched_shape_outcomes':dict(outcomes)}
    need(next(pulses,None) is None and study['counts']==full and study['manifest']==manifest,'complete audit')
    return {'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'counts':full,
            'independent_numeric_slots':3*full['source_rows'],'affine_optimizer_imported':False,'physical_validation':False}
