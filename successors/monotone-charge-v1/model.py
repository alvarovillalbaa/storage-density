"""Anchored monotone charge trend with frozen current-conditioned RC dynamics."""

import importlib.util
import hashlib
import math
from pathlib import Path

PARENT=Path(__file__).resolve().parent.parent/'nasa-voltage-model-v1'
spec=importlib.util.spec_from_file_location('monotone_frozen_voltage',PARENT/'model.py')
legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
KNOTS=(0.,.25,.5,.75,1.,1.25,1.5,1.75)


def trend_basis(charge):
    if not math.isfinite(charge):raise ValueError('finite incremental charge required')
    return [min(max(charge-a,0.),b-a) for a,b in zip(KNOTS,KNOTS[1:])]+[max(charge-KNOTS[-1],0.)]


def features(t,i,tau=None):
    if len(t)!=len(i) or len(t)<2 or any(not math.isfinite(v) for v in [*t,*i]):raise ValueError('paired finite input path required')
    if tau is not None and (not math.isfinite(tau) or tau<=0):raise ValueError('positive RC constant required')
    q=z=0.;rows=[];charge=[]
    for j in range(len(t)):
        if j:
            dt=t[j]-t[j-1]
            if dt<=0:raise ValueError('time must increase')
            q=math.fsum([q,dt*(i[j-1]+i[j])/7200])
            if tau is not None:z=legacy.propagate(z,i[j-1],i[j],dt,tau)
        rows.append([*trend_basis(q),i[j]-i[0]]+([] if tau is None else [z]));charge.append(q)
    return rows,charge


def predict(t,i,v0,coefficients,tau=None):
    beta=list(map(float,coefficients))
    if not math.isfinite(v0) or len(beta)!=(9 if tau is None else 10) or any(not math.isfinite(v) or v<0 for v in beta):raise ValueError('finite nonnegative coefficients and anchor required')
    X,_=features(t,i,tau)
    return [math.fsum([v0,-math.fsum(a*b for a,b in zip(row,beta))]) for row in X]


def score(records,coefficients,tau,training_charge_domain):
    rows=[]
    for record in records:
        t,i,v=record['t'],record['i'],record['v'];pred=predict(t,i,v[0],coefficients,tau);_,charge=features(t,i,tau)
        err=[a-b for a,b in zip(pred[1:],v[1:])];mse=math.fsum(e*e for e in err)/len(err)
        source=legacy.energy(t,v,i);modeled=legacy.energy(t,pred,i)
        if source<=0:raise ValueError('positive source terminal energy required')
        rows.append({'cell_id':record['cell_id'],'operation_index':record['operation_index'],'discharge_index':record['discharge_index'],
                     'scored_samples':len(err),'MSE_V2':format(mse,'.17g'),'RMSE_V':format(math.sqrt(mse),'.17g'),
                     'maximum_absolute_error_V':format(max(map(abs,err)),'.17g'),'mean_error_V':format(math.fsum(err)/len(err),'.17g'),
                     'source_sample_linear_energy_Wh':format(source,'.17g'),'predicted_sample_linear_energy_Wh':format(modeled,'.17g'),
                     'terminal_energy_relative_error':format(modeled/source-1,'.17g'),
                     'minimum_incremental_charge_Ah':format(min(charge),'.17g'),'maximum_incremental_charge_Ah':format(max(charge),'.17g'),
                     'scored_charge_domain_extrapolation_samples':sum(q<training_charge_domain[0]-1e-10 or q>training_charge_domain[1]+1e-10 for q in charge[1:]),
                     'prediction_sha256':hashlib.sha256(('\n'.join(format(x,'.17g') for x in pred)+'\n').encode()).hexdigest()})
    macro=math.fsum(float(r['MSE_V2']) for r in rows)/len(rows)
    return {'rows':rows,'macro_MSE_V2':format(macro,'.17g'),'macro_RMSE_V':format(math.sqrt(macro),'.17g'),
            'maximum_absolute_error_V':format(max(float(r['maximum_absolute_error_V']) for r in rows),'.17g'),
            'maximum_absolute_terminal_energy_relative_error':format(max(abs(float(r['terminal_energy_relative_error'])) for r in rows),'.17g'),
            'scored_charge_domain_extrapolation_samples':sum(r['scored_charge_domain_extrapolation_samples'] for r in rows)}
