"""Compare affine time and root-time fits on every registered pulse window."""
from collections import Counter
from fractions import Fraction as Q
from itertools import groupby

import kernel
import record


def screen(interval,budget):
    lo,hi = interval
    if lo>budget:
        return 'EXCLUDED'
    if hi<=budget:
        return 'COMPATIBLE'
    return 'UNRESOLVED_AT_BOUND'


def relative(root,linear):
    a,b = root
    c,d = linear
    if b<c:
        return 'SQRT_LOWER_ERROR'
    if d<a:
        return 'LINEAR_LOWER_ERROR'
    if a==b==c==d:
        return 'EXACT_TIE'
    return 'OVERLAP'


def window(core,delta,name,endpoints,p):
    t0 = core[0][1]
    lo,hi = [Q(x) if x is not None else None for x in endpoints]
    samples = [row for row in core if row[1]-t0>=lo and (hi is None or row[1]-t0<=hi)]
    item = {'window':name,'available_samples':len(samples)}
    if len(samples)<3 or (hi is not None and core[-1][1]-t0<hi):
        return {**item,'status':'WINDOW_NOT_COVERED'}
    points = [(i,t-t0,v) for i,t,_,v in samples]
    bits = p['root_grid_bits']
    currents = [row[2] for row in samples]
    linear = kernel.certificate(points,Q(0),bits,False)
    fixed = kernel.certificate(points,Q(0),bits,True)
    fit = kernel.unknown_onset(points,delta,fixed,p) if delta is not None else {'status':'NO_PRECEDING_NONACTIVE_SAMPLE'}
    masks = {model:[screen(interval,Q(b)) for b in p['screen_budgets_V']]
             for model,interval in [('linear_time',linear['error_interval_V']),
                                    ('sqrt_first_sample',fixed['error_interval_V'])]}
    order,improvement = None,None
    if fit['status']=='ENCLOSED':
        a,b = fit['error_interval_V']
        c,d = fixed['error_interval_V']
        improvement = [max(0,c-b),d-a]
        order = relative((a,b),linear['error_interval_V'])
        masks['sqrt_onset_bracket'] = [screen((a,b),Q(t)) for t in p['screen_budgets_V']]
    return {**item,'status':'EVALUATED','source_rows':[samples[0][0],samples[-1][0]],
            'current_range_A':[min(currents),max(currents)],
            'literal_minus_one_A_plateau':max(abs(v+1) for v in currents)<=Q(p['literal_current_near_minus_one_tolerance_A']),
            'linear_time':linear,'sqrt_first_sample':fixed,'sqrt_onset_bracket':fit,
            'sqrt_vs_linear':order,'timing_improvement_interval_V':improvement,'screens':masks}


def run(pin,p):
    pulses,manifest = [],[]
    thresholds = Q(p['active_abs_current_min_A'])
    for minutes,rows,expected in record.source(p):
        cores = [list(g) for yes,g in groupby(rows,key=lambda r:abs(r[2])>=thresholds) if yes]
        record.need(len(cores)==p['source_pulses_per_label'] and sum(map(len,cores))==expected,
                    'source pulse and active counts')
        for pos,core in enumerate(cores):
            first,last = core[0][0],core[-1][0]
            start = core[0][1]
            prior = rows[first-1] if first else None
            delta = start-prior[1] if prior is not None else None
            record.need(delta is None or delta>0,'positive sample onset bracket')
            pulses.append({'rest_label_min':minutes,'pulse':pos+1,'source_first':first,'source_last':last,
                           'active_samples':len(core),'first_active_time_s':start,'duration_s':core[-1][1]-start,
                           'prior_nonactive_source_row':first-1 if first else None,'delta_upper_s':delta,
                           'windows':[window(core,delta,n,r,p) for n,r in p['windows_s_from_first_active'].items()]})
        manifest.append({'rest_label_min':minutes,'source_rows':len(rows),'active_rows':expected,'pulses':len(cores)})
    all_windows = [w for v in pulses for w in v['windows']]
    valid = [w for w in all_windows if w['status']=='EVALUATED']
    fitted = [w for w in valid if w['sqrt_onset_bracket']['status']=='ENCLOSED']
    counts = {'traces':len(manifest),'source_rows':sum(r['source_rows'] for r in manifest),
              'active_rows':sum(r['active_rows'] for r in manifest),'pulses':len(pulses),'windows':len(all_windows),
              'evaluated_windows':len(valid),'onset_enclosed_windows':len(fitted),
              'onset_no_prior_windows':len(valid)-len(fitted),
              'fixed_window_point_checks':sum(w['available_samples']*2 for w in valid),
              'onset_window_point_checks':sum(w['available_samples'] for w in fitted),
              'onset_cover_cells':sum(len(w['sqrt_onset_bracket']['cover']) for w in fitted),
              'matched_shape_outcomes':dict(Counter(w['sqrt_vs_linear'] for w in fitted))}
    return {**record.header(pin,p),'manifest':manifest,'pulses':pulses,'counts':counts}
