"""Recompute crossing work using Decimal voltages and product Simpson quadrature."""

from decimal import Decimal as D, localcontext

from records import require
from run import kernels,predict,summarize


def segment(t,v,i,k,portion):
    start,stop = v[k:k+2]
    first,last = i[k:k+2]
    vb = start+(stop-start)*portion
    ib = first+(last-first)*portion
    dt = (t[k+1]-t[k])*portion
    return dt*(start*first+(start+vb)*(first+ib)+vb*ib)/21600


def cumulative(t,v,i):
    path = [D(0)]
    for j in range(len(t)-1):
        path.append(path[-1]+segment(t,v,i,j,D(1)))
    return path


def event(t,v,i,path,cut):
    indices = [j for j,val in enumerate(v) if val<=cut]
    if not indices:
        return {'status':'right_censored'}
    right,*_ = indices
    if right==0:
        return {'status':'at_or_below_initial'}
    before = right-1
    portion = (cut-v[before])/(v[right]-v[before])
    instant = t[before]*(1-portion)+t[right]*portion
    return {'status':'crossed','left_index':before,'fraction':portion,'elapsed_s':instant-t[0],
            'energy_Wh':path[before]+segment(t,v,i,before,portion)}


def reference(r, models, electrical, thresholds):
    t,v,i = ([D(value) for value in r[key]] for key in ('t','v','i'))
    limits = {k:D(float(k)) for k in thresholds}
    source = cumulative(t,v,i)
    observed = {name:event(t,v,i,source,cut) for name,cut in limits.items()}
    calculated = {}
    for model,card in models.items():
        predicted = predict(r,model,card,electrical,independent=True)
        work = cumulative(t,predicted,i)
        stops = {}
        for name,obs in observed.items():
            est = event(t,predicted,i,work,limits[name])
            row = {'forecast':est}
            a,b = obs['status'],est['status']
            if a=='at_or_below_initial':
                require(b==a,'same initial voltage anchor')
                row['status'] = a
            elif a=='right_censored':
                row['status'] = 'both_censored' if b=='right_censored' else 'predicted_only'
            else:
                j,z = obs['left_index'],obs['fraction']
                estimated_at_obs = work[j]+segment(t,predicted,i,j,z)
                row['same_stop_error_Wh'] = estimated_at_obs-obs['energy_Wh']
                if b=='right_censored':
                    row['status'] = 'observed_only'
                else:
                    require(b=='crossed','paired internal stop')
                    row.update({'status':'paired','own_stop_error_Wh':est['energy_Wh']-obs['energy_Wh'],
                                'moved_stop_effect_Wh':est['energy_Wh']-estimated_at_obs,
                                'stop_time_error_s':est['elapsed_s']-obs['elapsed_s']})
            stops[name] = row
        calculated[model] = {'full_error_Wh':work[-1]-source[-1],'cutoffs':stops}
    return {'operation':r['operation_index'],'samples':len(t),'record_span_s':t[-1]-t[0],
            'full_measured_Wh':source[-1],'measured':observed,'models':calculated}


def check(a,b,tol,label):
    if isinstance(b,dict):
        require(a.keys()==b.keys(),f'same keys at {label}')
        for name in b:
            check(a[name],b[name],tol,label+'/'+name)
    elif isinstance(b,(float,D)):
        x,y = D(a),D(b)
        require(abs(x-y)<=tol*(1+abs(y)),f'independent metric differs at {label}')
    else:
        require(a==b,f'independent disposition differs at {label}')


def audit(p, prior, records, models, report):
    labels = [p['primary_cutoff_V'],*p['sensitivity_cutoffs_V']]
    electrical = kernels(independent=True)
    tolerance = D(p['audit_relative_and_absolute_tolerance'])
    recovered = {}
    with localcontext() as context:
        context.prec = 80
        for cell,batch in records.items():
            evidence = []
            for r,saved in zip(batch,report['records'][cell],strict=True):
                row = reference(r,models,electrical,labels)
                check(saved,row,tolerance,f'{cell}/{row["operation"]}')
                evidence.append(row)
            recovered[cell] = evidence
            check(report['summary']['cells'][cell],summarize(evidence,labels,models),tolerance,cell)
        samples = [row for batch in recovered.values() for row in batch]
        check(report['summary']['all'],summarize(samples,labels,models),tolerance,'all')
        for group,table in report['summary']['conditions'].items():
            subset = [r for cell,batch in recovered.items() if prior['source_identity'][cell]['group']==group for r in batch]
            check(table,summarize(subset,labels,models),tolerance,group)
    counts = {'cells':len(recovered),'discharges':len(samples),'recorded_samples':sum(r['samples'] for r in samples),
              'model_cutoff_roles':len(samples)*len(models)*len(labels)}
    require(counts==report['counts'],'complete independent cutoff roles')
    return {'status':'PASS','counts':counts,'freeze_sha256':report['freeze_sha256'],
            'reconstructed_voltage_samples':counts['recorded_samples']*len(models),
            'checked_cutoff_roles':counts['model_cutoff_roles'],'reference_precision_digits':80}
