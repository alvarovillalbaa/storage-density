"""Anchored initial-state projection with an explicit prefix information boundary."""

import math


ARMS=('rint','oneRC_zero','oneRC_prefix_state','oneRC_prefix_bias','oneRC_suffix_oracle')


def gain(elapsed,tau=100.):
    if not math.isfinite(elapsed) or not math.isfinite(tau) or elapsed<0 or tau<=0:
        raise ValueError('finite nonnegative elapsed time and positive tau required')
    return -math.expm1(-elapsed/tau)


def project(gains,residuals):
    if len(gains)!=len(residuals) or not gains:
        raise ValueError('paired nonempty scalar projection required')
    if not all(math.isfinite(g) and 0<g<=1 for g in gains) or not all(math.isfinite(r) for r in residuals):
        raise ValueError('finite residuals and positive bounded gains required')
    gram=math.fsum(g*g for g in gains)
    if gram<=0:raise ValueError('degenerate projection')
    scalar=math.fsum(g*r for g,r in zip(gains,residuals))/gram
    return {'p0_V':scalar,'bias_V':math.fsum(residuals)/len(residuals),
            'gain_gram':gram,'Linf_to_p0_gain':math.fsum(abs(g) for g in gains)/gram,
            'normal_equation_residual':math.fsum(g*(r-scalar*g) for g,r in zip(gains,residuals))}


def fit_prefix(samples,cutoff,minimum=2):
    if not math.isfinite(cutoff) or cutoff<=0 or minimum<2 or len(samples)<minimum:
        raise ValueError('insufficient prefix or invalid cutoff')
    times=[s['elapsed_s'] for s in samples]
    if not all(math.isfinite(t) and 0<t<=cutoff for t in times) or any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError('prefix contains future,anchor,duplicate or unordered observation')
    result=project([s['gain'] for s in samples],[s['residual_V'] for s in samples])
    result['prefix_samples']=len(samples)
    return result


def paths(record,old_model,models):
    t=record['t'];current=record['i']
    if len(t)<2 or len(t)!=len(current) or any(b<=a for a,b in zip(t,t[1:])):
        raise ValueError('paired increasing current path required')
    # The frozen predictor receives just one voltage, never the future label path.
    model_input={'t':t,'i':current,'v':[record['v'][0]]}
    rint=old_model.predict(model_input,models['rint'][0],None)
    zero=old_model.predict(model_input,models['oneRC'][0],models['oneRC'][1])
    elapsed=[x-t[0] for x in t]
    return {'elapsed':elapsed,'gains':[gain(x,models['oneRC'][1]) for x in elapsed],
            'rint':rint,'zero':zero}


def prefix(path,voltage,cutoff):
    return fit_prefix([{'elapsed_s':t,'gain':g,'residual_V':v-b}
                       for t,g,v,b in zip(path['elapsed'],path['gains'],voltage,path['zero']) if 0<t<=cutoff],cutoff)


def errors(predicted,observed):
    if len(predicted)!=len(observed) or not observed:raise ValueError('nonempty matched score path required')
    residuals=[p-v for p,v in zip(predicted,observed)]
    mse=math.fsum(e*e for e in residuals)/len(residuals)
    return {'MSE_V2':mse,'RMSE_V':math.sqrt(mse),'maximum_absolute_error_V':max(map(abs,residuals)),
            'mean_error_V':math.fsum(residuals)/len(residuals)}


def evaluate(path,voltage,cutoff,score_after=300.):
    fitted=prefix(path,voltage,cutoff)
    indices=[j for j,t in enumerate(path['elapsed']) if t>score_after]
    if not indices:raise ValueError('common late suffix absent')
    targets=[voltage[j] for j in indices];gains=[path['gains'][j] for j in indices]
    base=[path['zero'][j] for j in indices]
    oracle=project(gains,[v-b for v,b in zip(targets,base)])
    predictions={'rint':[path['rint'][j] for j in indices],'oneRC_zero':base,
                 'oneRC_prefix_state':[b+fitted['p0_V']*g for b,g in zip(base,gains)],
                 'oneRC_prefix_bias':[b+fitted['bias_V'] for b in base],
                 'oneRC_suffix_oracle':[b+oracle['p0_V']*g for b,g in zip(base,gains)]}
    scores={name:errors(predicted,targets) for name,predicted in predictions.items()}
    lower=scores['oneRC_suffix_oracle']['MSE_V2']
    inequalities=all(lower<=scores[name]['MSE_V2']+1e-12 for name in ('oneRC_zero','oneRC_prefix_state'))
    passed=inequalities and abs(fitted['normal_equation_residual'])<=1e-10
    return {'prefix':fitted,'scored_samples':len(indices),'first_scored_elapsed_s':path['elapsed'][indices[0]],
            'last_scored_elapsed_s':path['elapsed'][indices[-1]],'score_index_start':indices[0],
            'suffix_oracle_p0_V':oracle['p0_V'],'suffix_prediction_Linf_noise_gain':max(map(abs,gains))*fitted['Linf_to_p0_gain'],
            'scores':scores,'oracle_MSE_inequalities_pass':inequalities,'numeric_status':'PASS' if passed else 'FAIL'}
