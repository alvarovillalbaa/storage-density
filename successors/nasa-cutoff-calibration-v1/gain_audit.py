"""Certify calibration optima and independently recompute cutoff predictions."""

from decimal import Decimal as D,localcontext

from records import require
from run import pool


def first_stop(voltage, cutoff):
    positions = [i for i,value in enumerate(voltage) if value<=cutoff]
    if not positions or positions[0]==0:
        return None
    last = positions[0]
    fraction = (cutoff-voltage[last-1])/(voltage[last]-voltage[last-1])
    return last-1,fraction


def reported(t,i,v,threshold,point):
    if v[0]<=threshold:
        return {'status':'at_or_below_initial'}
    if point is None:
        return {'status':'right_censored'}
    last,position = point
    stop = (1-position)*t[last]+position*t[last+1]
    voltage = (1-position)*v[last]+position*v[last+1]
    current = (1-position)*i[last]+position*i[last+1]
    times,volts,amps = (seq[:last+1]+[end] for seq,end in ((t,stop),(v,voltage),(i,current)))
    power = sum((right-left)*(v0*i0+(v0+v1)*(i0+i1)+v1*i1)/21600
                for left,right,v0,v1,i0,i1 in zip(times[:-1],times[1:],volts[:-1],volts[1:],amps[:-1],amps[1:],strict=True))
    return {'status':'crossed','elapsed_s':stop-t[0],'energy_Wh':power}


def derive(drop, observed, measured, threshold):
    base = measured[0]
    pairs = list(zip(drop[1:],measured[1:],strict=True))
    xx = sum(x*x for x,_ in pairs)/len(pairs)
    xy = sum(x*(base-y) for x,y in pairs)/len(pairs)
    if base<=threshold:
        event = None
    elif observed is None:
        event = max(drop),base-threshold,True
    else:
        k,z = observed
        largest = max(max(drop[:k+1]),(1-z)*drop[k]+z*drop[k+1])
        event = largest,base-threshold,False
    return xx,xy,event


def certify(gain, rows, censoring, tol):
    g = D(gain)
    require(g>=0,'nonnegative gain')
    derivative,scale = D(0),D(0)
    if censoring:
        for _,_,event in rows:
            if event is None:
                continue
            x,y,censored = event
            error = g*x-y
            derivative += x*(max(D(0),error) if censored else error)
            scale += abs(x*y)
    else:
        for xx,xy,_ in rows:
            derivative += g*xx-xy
            scale += abs(xy)
    bound = tol*(1+scale)
    require((-bound<=derivative<=bound) if g else derivative>=-bound,
            'independent nonnegative optimum conditions')


def compare_record(observed,predicted,guard):
    if observed['status']=='at_or_below_initial':
        require(predicted['status']=='at_or_below_initial','same first voltage')
        return {'status':'at_or_below_initial'}
    if observed['status']=='right_censored':
        return {'status':'predicted_only' if predicted['status']=='crossed' else 'both_censored'}
    if predicted['status']=='right_censored':
        return {'status':'observed_only'}
    error = predicted['elapsed_s']-observed['elapsed_s']
    return {'status':'paired','time_error_s':error,'timely':abs(error)<=guard,
            'energy_error_Wh':predicted['energy_Wh']-observed['energy_Wh']}


def check(a,b,tol,context):
    if isinstance(b,dict):
        require(a.keys()==b.keys(),f'matching shape {context}')
        for name in b:
            check(a[name],b[name],tol,context+'/'+name)
    elif isinstance(b,(float,D)):
        value = D(b)
        require(abs(D(a)-value)<=tol*(1+abs(value)),f'independent magnitude {context}')
    else:
        require(a==b,f'independent disposition {context}')


def audit(p,identity,records,models,parent,report):
    tol = D(p['audit_relative_and_absolute_tolerance'])
    cutoff = D(float(p['cutoff_V']))
    kernels = parent.kernels(independent=True)
    training, audited_rows = {},{}
    gains = report['calibration']
    optimizations = 0
    with localcontext() as ctx:
        ctx.prec = 80
        for cell,batch in records.items():
            moments,data = [],[]
            training[cell] = moments
            audited_rows[cell] = data
            for r,line in zip(batch,report['records'][cell],strict=True):
                t,i,v = ([D(val) for val in r[key]] for key in ('t','i','v'))
                point = first_stop(v,cutoff)
                source = reported(t,i,v,cutoff,point)
                cases,guides = {},{}
                for model,card in models.items():
                    frozen = parent.predict(r,model,card,kernels,independent=True)
                    drop = [v[0]-vhat for vhat in frozen]
                    guides[model] = derive(drop,point,v,cutoff)
                    cases[model] = {}
                    for arm,value in gains[cell]['gains'][model].items():
                        gain = D(value)
                        candidate = [v[0]-gain*x for x in drop]
                        predicted = reported(t,i,candidate,cutoff,first_stop(candidate,cutoff))
                        cases[model][arm] = {'forecast':predicted,**compare_record(source,predicted,p['arrival_tolerance_s'])}
                independently = {'operation':r['operation_index'],'measured':source,'models':cases}
                check(line,independently,tol,f'{cell}/{r["operation_index"]}')
                moments.append(guides)
                data.append(independently)
            check(report['summary']['cells'][cell],pool(data,models,p['arms']),tol,cell)
        for cell,output in gains.items():
            label = identity[cell]['group']
            current = [k for k in records if k!=cell and identity[k]['group']==label]
            different = [k for k in records if identity[k]['group']!=label]
            require(output['within_cells']==current and output['opposite_cells']==different and output['condition']==label,
                    'whole-cell exclusion and calibration provenance')
            for model,params in output['gains'].items():
                same = [x[model] for key in current for x in training[key]]
                opposite = [x[model] for key in different for x in training[key]]
                require(params['frozen']==1,'same frozen gain')
                certify(params['within_voltage'],same,False,tol)
                certify(params['within_cutoff'],same,True,tol)
                certify(params['opposite_cutoff'],opposite,True,tol)
                optimizations += 3
        pooled = [r for group in audited_rows.values() for r in group]
        check(report['summary']['all'],pool(pooled,models,p['arms']),tol,'pooled')
        for group,stored in report['summary']['conditions'].items():
            rows = [r for cell,batch in audited_rows.items() if identity[cell]['group']==group for r in batch]
            check(stored,pool(rows,models,p['arms']),tol,group)
    counts = {'cells':len(records),'discharges':len(pooled),'fit_gains':optimizations,
              'cutoff_roles':len(pooled)*len(models)*len(p['arms'])}
    require(counts==report['counts'],'complete independent counts')
    return {'status':'PASS','freeze_sha256':report['freeze_sha256'],'counts':counts,
            'independent_optimality_checks':optimizations,'matched_cutoff_roles':counts['cutoff_roles'],
            'decimal_digits':80}
