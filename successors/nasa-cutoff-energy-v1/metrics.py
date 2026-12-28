"""Integrate signed terminal work and retain first-crossing dispositions."""

from math import fsum


def partial(duration, v0, v1, i0, i1, fraction):
    dv,di = v1-v0,i1-i0
    z = fraction
    return duration*fsum((v0*i0*z,(v0*di+i0*dv)*z*z/2,dv*di*z*z*z/3))/3600


def prefix(time, voltage, current):
    energy = [0.0]
    for j in range(len(time)-1):
        increment = partial(time[j+1]-time[j],*voltage[j:j+2],*current[j:j+2],1.0)
        energy.append(fsum((energy[-1],increment)))
    return energy


def crossing(voltage, threshold):
    if voltage[0]<=threshold:
        return {'status':'at_or_below_initial'}
    for right,value in enumerate(voltage[1:],1):
        if value<=threshold:
            before = voltage[right-1]
            return {'status':'crossed','left_index':right-1,'fraction':(before-threshold)/(before-value)}
    return {'status':'right_censored'}


def elapsed(time, event):
    j,z = event['left_index'],event['fraction']
    return time[j]-time[0] + z*(time[j+1]-time[j])


def energy_at(time, voltage, current, cached, event):
    j,z = event['left_index'],event['fraction']
    return fsum((cached[j],partial(time[j+1]-time[j],*voltage[j:j+2],*current[j:j+2],z)))


def locate(t, v, i, energy, cutoff):
    event = crossing(v,cutoff)
    if event['status']=='crossed':
        event.update({'elapsed_s':elapsed(t,event),'energy_Wh':energy_at(t,v,i,energy,event)})
    return event


def separate(measured, predicted, shape_error):
    if measured['status']=='at_or_below_initial':
        return {'status':'at_or_below_initial'}
    earlier,later = (x['status']=='crossed' for x in (measured,predicted))
    if not earlier:
        return {'status':'predicted_only' if later else 'both_censored'}
    if not later:
        return {'status':'observed_only','same_stop_error_Wh':shape_error}
    delta = predicted['energy_Wh']-measured['energy_Wh']
    return {'status':'paired','same_stop_error_Wh':shape_error,'own_stop_error_Wh':delta,
            'moved_stop_effect_Wh':delta-shape_error,'stop_time_error_s':predicted['elapsed_s']-measured['elapsed_s']}
