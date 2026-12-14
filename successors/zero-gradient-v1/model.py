"""Exact rational recovery geometry and zero-gradient classifications."""
from fractions import Fraction as Q
from math import comb
import record


def geometry_card():
    coefficients=[Q(0),Q(0),Q(0),Q(10),Q(-15),Q(6)]
    derivative=[(i+1)*coefficients[i+1] for i in range(5)]
    gradient=sum((x*y/Q(i+j+1) for i,x in enumerate(derivative) for j,y in enumerate(derivative)),Q(0))
    return {'S_coefficients':list(map(str,coefficients)),
        'integral_S':str(sum((x/Q(i+1) for i,x in enumerate(coefficients)),Q(0))),
        'integral_Sprime_squared':str(gradient),'Sprime_endpoint_values':['0','0'],
        'Ssecond_endpoint_values':['0','0'],'nonnegative_derivative_factorization':'30*t^2*(1-t)^2'}


def critical(a):
    if not 0<a<=Q(1,4): raise ValueError('registered critical amplitude domain')
    low=sum((Q(comb(2*k,k),2*k*(2*k-1))*a**(2*k) for k in range(2,9)),Q(0))
    tail=(4*a*a)**9/(18*17*(1-4*a*a))
    return {'amplitude':str(a),'energy_interval':[str(low),str(low+tail)],'quartic_lower_bound':str(a**4/2)}


def execute(pin,p):
    parent,bulk=record.sources(); profiles={str(x['w']):x for x in bulk['profiles']}
    points={(str(x['w']),str(x['x'])):x for x in bulk['states']}; rows=[]; curves=[]
    for view in parent['views']:
        w,m=Q(view['w']),Q(view['mean']); profile=profiles[str(w)]; point=points[(str(w),str(m))]
        h=1/(m*(1-m))-2*w
        local='STRICT_LOCAL_UNIFORM_MINIMUM' if h>0 else 'NOT_LOCAL_MINIMUM' if h<0 else 'CRITICAL_STRICT_GLOBAL_MINIMUM' if w==2 and m==Q(1,2) else 'NOT_LOCAL_MINIMUM_CUBIC'
        mixed=point['location']=='TWO_PHASE_LEVER_RULE'
        row={'view_id':view['view_id'],'w':str(w),'mean':str(m),'curvature':str(h),
            'local_uniform_status':local,'H1_attainment':'INFIMUM_NOT_ATTAINED' if mixed else 'UNIFORM_UNIQUE_GLOBAL_MINIMUM',
            'measurable_attainment':'TWO_VALUED_MIXTURE' if mixed else 'UNIFORM_UNIQUE_GLOBAL_MINIMUM',
            'infimum_interval':list(map(str,point['equilibrium_free_energy'])),
            'source_state_ids':[r['case_id'] for r in parent['source_rows'] if r['w']==view['w'] and r['mean']==view['mean']],
            'recovery_curve_ids':[]}
        if mixed:
            a=profile['binodal'][0]; lowfraction=point['alpha_fraction']; cap=2*min(lowfraction[0],1-lowfraction[1])
            if not 0<cap<=1: raise ValueError('positive inventory-compatible cap required')
            center=points[(str(w),'1/2')]['homogeneous_free_energy']
            Bhi=center[1]-point['equilibrium_free_energy'][0]; dhi=1-2*a[0]
            coefficient=Bhi+Q(5,63)*dhi*dhi
            if not Bhi>0: raise ValueError('strict positive barrier upper required')
            row.update(binodal_lower_interval=list(map(str,a)),low_phase_fraction_interval=list(map(str,lowfraction)),
                width_cap_lower=str(cap),barrier_upper=str(Bhi),recovery_coefficient_upper=str(coefficient))
            for k in p['width_steps']:
                tau=cap/2**k; b=tau*tau; identifier=view['view_id']+':k'+str(k)
                curves.append({'curve_id':identifier,'view_id':view['view_id'],'width_step':k,'width':str(tau),'b':str(b),
                    'low_plateau_length_interval':[str(x-tau/2) for x in lowfraction],
                    'high_plateau_length_interval':[str(1-lowfraction[1]-tau/2),str(1-lowfraction[0]-tau/2)],
                    'inventory_residual':'0','energy_excess_above_bulk_infimum_upper':str(tau*coefficient),
                    'status':'ADMISSIBLE_RECOVERY_UPPER_BOUND','stationary_profile':False})
                row['recovery_curve_ids'].append(identifier)
        rows.append(row)
    boundaries=[]
    for profile in bulk['profiles']:
        w=profile['w']
        if w<=2: continue
        for side,box in zip(['lower','upper'],profile['spinodal'],strict=True):
            def f3(x): return (2*x-1)/(x*x*(1-x)*(1-x))
            f=[f3(x) for x in box]; sign=1 if side=='lower' else -1
            cubic=sorted(sign*x/8 for x in f)
            if cubic[1]>=0: raise ValueError('negative cubic certificate required')
            boundaries.append({'w':str(w),'side':side,'mean_interval':list(map(str,box)),
                'exact_root_definition':'m*(1-m)=1/(2*w)','second_mode_sign':sign,
                'cubic_energy_coefficient_interval':list(map(str,cubic)),
                'H1_local_uniform_status':'NOT_LOCAL_MINIMUM_CUBIC'})
    from collections import Counter
    counts={'parameter_views':len(rows),'source_states_preserved':1470,'zero_gradient_H1_statuses':dict(Counter(r['H1_attainment'] for r in rows)),
        'local_uniform_statuses':dict(Counter(r['local_uniform_status'] for r in rows)),
        'recovery_curves':len(curves),'spinodal_cubic_boundaries':len(boundaries),'critical_finite_curves':len(p['critical_amplitudes'])}
    return {'version':record.VERSION,'freeze_sha256':pin,'status':'PASS','counts':counts,'views':rows,'recovery_curves':curves,
        'spinodal_boundaries':boundaries,'critical_curves':[critical(Q(a)) for a in p['critical_amplitudes']],
        'source_states_sha256':__import__('hashlib').sha256(record.encoded(parent['source_rows'])).hexdigest(),
        'proof':p['proof'],'geometry_card':geometry_card(),'limits':p['limits'],'new_measurements':0,'physical_validation':False,
        'finite_positive_b_global_phase_map_solved':False,'stationary_optimizer_computed':False,
        'physical_interface_width_identified':False,'operating_authority':'none'}
