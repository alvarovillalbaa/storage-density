"""Independent Decimal70 forced states, scalar projections and suffix errors."""

from decimal import Decimal as D, localcontext


def binary(value):
    return D.from_float(float(value))


def dot(a,b):
    return sum((x*y for x,y in zip(a,b)),D(0))


def projection(gains,residuals):
    gram=dot(gains,gains)
    scalar=dot(gains,residuals)/gram
    return {'p0_V':scalar,'bias_V':sum(residuals,D(0))/len(residuals),'gain_gram':gram,
            'Linf_to_p0_gain':sum((abs(g) for g in gains),D(0))/gram,
            'normal_equation_residual':dot(gains,[r-scalar*g for g,r in zip(gains,residuals)])}


def paths(record,models):
    times=list(map(binary,record['t']));current=list(map(binary,record['i']));v0=binary(record['v'][0])
    beta0=list(map(binary,models['rint'][0]));beta1=list(map(binary,models['oneRC'][0]));tau=binary(models['oneRC'][1])
    q=z=D(0);elapsed=[t-times[0] for t in times];zero=[];rint=[]
    for j,t in enumerate(times):
        if j:
            h=t-times[j-1];slope=(current[j]-current[j-1])/h
            z=current[j]-tau*slope+(z-current[j-1]+tau*slope)*(-h/tau).exp()
            q+=h*(current[j]+current[j-1])/7200
        rint.append(v0+beta0[0]*q+beta0[1]*q*q-beta0[2]*(current[j]-current[0]))
        zero.append(v0+beta1[0]*q+beta1[1]*q*q-beta1[2]*(current[j]-current[0])-beta1[3]*z)
    return {'elapsed':elapsed,'gains':[1-(-t/tau).exp() for t in elapsed],'zero':zero,'rint':rint}


def score(predicted,observed):
    error=[p-v for p,v in zip(predicted,observed)]
    mse=dot(error,error)/len(error)
    return {'MSE_V2':mse,'RMSE_V':mse.sqrt(),'maximum_absolute_error_V':max(map(abs,error)),
            'mean_error_V':sum(error,D(0))/len(error)}


def evaluate(path,voltage,cutoff):
    observed=list(map(binary,voltage));prefix=[j for j,t in enumerate(path['elapsed']) if 0<t<=cutoff]
    suffix=[j for j,t in enumerate(path['elapsed']) if t>300]
    if len(prefix)<2 or not suffix:raise ValueError('independent information partition unavailable')
    fitted=projection([path['gains'][j] for j in prefix],[observed[j]-path['zero'][j] for j in prefix])
    gains=[path['gains'][j] for j in suffix];base=[path['zero'][j] for j in suffix];target=[observed[j] for j in suffix]
    oracle=projection(gains,[v-b for v,b in zip(target,base)])
    predictions={'rint':[path['rint'][j] for j in suffix],'oneRC_zero':base,
                 'oneRC_prefix_state':[b+fitted['p0_V']*g for b,g in zip(base,gains)],
                 'oneRC_prefix_bias':[b+fitted['bias_V'] for b in base],
                 'oneRC_suffix_oracle':[b+oracle['p0_V']*g for b,g in zip(base,gains)]}
    return {'prefix':dict(fitted,prefix_samples=len(prefix)),'scored_samples':len(suffix),
            'first_scored_elapsed_s':path['elapsed'][suffix[0]],'last_scored_elapsed_s':path['elapsed'][suffix[-1]],
            'score_index_start':suffix[0],'suffix_oracle_p0_V':oracle['p0_V'],
            'suffix_prediction_Linf_noise_gain':max(map(abs,gains))*fitted['Linf_to_p0_gain'],
            'scores':{name:score(pred,target) for name,pred in predictions.items()}}


def check_record(record,models,cutoffs):
    with localcontext() as ctx:
        ctx.prec=70
        path=paths(record,models)
        return {cutoff:evaluate(path,record['v'],D(cutoff)) for cutoff in cutoffs}
