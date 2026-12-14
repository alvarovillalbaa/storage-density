"""Conditional inversion of k=phi*(P-Pwater)/x at a frozen model state."""
from intervals import B,scalar,water_status

def invert(P,K,x_interval,numerator,vapor_fraction,multipliers):
    P,K,N,y=map(scalar,[P,K,numerator,vapor_fraction]);x=B(*x_interval)
    if P<=0 or K<=0 or N<=0 or not 0<x.lo<=x.hi<1 or not 0<y<1:raise ValueError('positive scalars and interior mole fractions required')
    ratios=[scalar(v) for v in multipliers]
    if not ratios or any(r<=0 for r in ratios) or len(set(ratios))!=len(ratios):raise ValueError('distinct positive fugacity multipliers required')
    phi=N/(P*y);water=P*(1-y);proxy=N/x;ratio=K*x/N;required_water=P-K*x/phi;minimum_phi=K*x/P
    curve=[]
    for r in ratios:
        box=P-K*x/(r*phi)
        curve.append({'fugacity_multiplier_exact':str(r),'required_water_pressure_Pa_exact':box.dump(),'water_pressure_status':water_status(box)})
    return {'composition_interval_exact':x.dump(),'frozen_numerator_Pa_exact':str(N),'frozen_vapor_O2_fraction_exact':str(y),'frozen_pure_O2_fugacity_scalar_exact':str(phi),'frozen_water_pressure_Pa_exact':str(water),'frozen_processing_proxy_Pa_exact':proxy.dump(),'proxy_minus_reported_relative_exact':(proxy/K-1).dump(),'required_fugacity_multiplier_at_frozen_water_exact':ratio.dump(),'required_fugacity_at_frozen_water_exact':(phi*ratio).dump(),'required_water_pressure_at_frozen_fugacity_Pa_exact':required_water.dump(),'water_pressure_shift_from_frozen_Pa_exact':(required_water-water).dump(),'water_only_status':water_status(required_water),'maximum_proxy_over_nonnegative_water_Pa_exact':(phi*P/x).dump(),'minimum_fugacity_over_nonnegative_water_exact':minimum_phi.dump(),'minimum_fugacity_multiplier_over_nonnegative_water_exact':(minimum_phi/phi).dump(),'joint_tradeoff':curve}
