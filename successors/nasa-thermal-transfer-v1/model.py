"""Fit a heating response to complete nonanchor temperature trajectories."""

from math import fsum, sqrt


def response(time,current,first,ambient,tau):
    """Return the anchored and unit-heating components, independent of target temperatures."""
    excess = first-ambient
    heated = 0.0
    for a,b,i in zip(time[:-1],time[1:],current[:-1],strict=True):
        dt = b-a
        alpha = 1.0 if tau is None else 1.0+dt/tau
        excess /= alpha
        heated = (heated+dt*i*i)/alpha
        yield ambient+excess, heated


def record_terms(record,tau):
    basis = response(record.time,record.current,record.temperature[0],record.ambient,tau)
    values = [(x*x,x*(truth-base),(truth-base)**2)
              for (base,x),truth in zip(basis,record.temperature[1:],strict=True)]
    return tuple(fsum(column)/len(values) for column in zip(*values,strict=True))


def coefficients(terms,cells,tau):
    rows = [item for cell in cells for item in terms[cell][tau]]
    aa,ab,bb = [fsum(v)/len(rows) for v in zip(*rows,strict=True)]
    beta = max(0.0,ab/aa) if aa else 0.0
    return {'tau_s':tau,'beta_K_per_A2_s':beta,
            'training_macro_MSE_K2':max(0.0,fsum((bb,-2.0*beta*ab,beta*beta*aa)))}


def scores(records,card):
    outcomes = []
    for record in records:
        first = record.temperature[0]
        if card is None:
            predictions = [first]*(len(record.time)-1)
        else:
            beta,tau = card['beta_K_per_A2_s'],card['tau_s']
            predictions = [base+beta*x for base,x in
                           response(record.time,record.current,first,record.ambient,tau)]
        residuals = [a-b for a,b in zip(predictions,record.temperature[1:],strict=True)]
        outcomes.append({'operation':record.operation,'nonanchor_count':len(residuals),
                         'MSE_K2':fsum(e*e for e in residuals)/len(residuals),
                         'maximum_abs_K':max(map(abs,residuals)),'final_signed_K':residuals[-1]})
    return {'macro_RMSE_K':sqrt(fsum(r['MSE_K2'] for r in outcomes)/len(outcomes)),
            'maximum_abs_K':max(r['maximum_abs_K'] for r in outcomes),'records':outcomes}
