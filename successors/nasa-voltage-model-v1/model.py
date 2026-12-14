"""Initial-voltage-conditioned charge trend plus passive Rint/one-RC drop."""
import hashlib
import math

def propagate(z,i0,i1,dt,tau):
    if dt<=0 or tau<=0:raise ValueError('positive time and RC constant required')
    gain=-math.expm1(-dt/tau)
    return math.fsum([z,gain*(i0-z),(i1-i0)*(1-tau*gain/dt)])

def features(record,tau=None):
    t,i=record['t'],record['i'];q=z=0.;rows=[]
    if len(t)!=len(i) or len(t)<2:raise ValueError('paired input path required')
    for j in range(len(t)):
        if j:
            dt=t[j]-t[j-1]
            if dt<=0:raise ValueError('input time must increase')
            q=math.fsum([q,dt*(i[j-1]+i[j])/7200])
            if tau is not None:z=propagate(z,i[j-1],i[j],dt,tau)
        rows.append([q,q*q,-(i[j]-i[0])]+([] if tau is None else [-z]))
    return rows

def predict(record,coefficients,tau=None):
    beta=list(map(float,coefficients));X=features(record,tau)
    if any(len(x)!=len(beta) for x in X):raise ValueError('model coefficient shape differs')
    return [math.fsum([record['v'][0],* (a*b for a,b in zip(x,beta))]) for x in X]

def energy(t,v,i):
    return math.fsum((t[j+1]-t[j])*(2*v[j]*i[j]+v[j]*i[j+1]+v[j+1]*i[j]+2*v[j+1]*i[j+1])/21600 for j in range(len(t)-1))

def score(records,coefficients,tau=None):
    rows=[]
    for r in records:
        predicted=predict(r,coefficients,tau);errors=[a-b for a,b in zip(predicted[1:],r['v'][1:])];mse=math.fsum(e*e for e in errors)/len(errors);observed=energy(r['t'],r['v'],r['i']);modeled=energy(r['t'],predicted,r['i'])
        if observed<=0:raise ValueError('positive source discharge terminal energy required')
        rows.append({'cell_id':r['cell_id'],'operation_index':r['operation_index'],'discharge_index':r['discharge_index'],'scored_samples':len(errors),'MSE_V2':format(mse,'.17g'),'RMSE_V':format(math.sqrt(mse),'.17g'),'maximum_absolute_error_V':format(max(map(abs,errors)),'.17g'),'mean_error_V':format(math.fsum(errors)/len(errors),'.17g'),'source_sample_linear_energy_Wh':format(observed,'.17g'),'predicted_sample_linear_energy_Wh':format(modeled,'.17g'),'terminal_energy_relative_error':format(modeled/observed-1,'.17g'),'prediction_sha256':hashlib.sha256(('\n'.join(format(v,'.17g') for v in predicted)+'\n').encode()).hexdigest()})
    macro=math.fsum(float(r['MSE_V2']) for r in rows)/len(rows)
    return {'rows':rows,'macro_MSE_V2':format(macro,'.17g'),'macro_RMSE_V':format(math.sqrt(macro),'.17g'),'maximum_absolute_error_V':format(max(float(r['maximum_absolute_error_V']) for r in rows),'.17g'),'maximum_absolute_terminal_energy_relative_error':format(max(abs(float(r['terminal_energy_relative_error'])) for r in rows),'.17g')}
