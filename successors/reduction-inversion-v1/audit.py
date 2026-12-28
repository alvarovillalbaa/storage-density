"""Independent cross-multiplied rational identities and physical-domain logic."""
from collections import Counter
from fractions import Fraction as F

def check(report,protocol,registered):
    try:return _check(report,protocol,registered)
    except (KeyError,ValueError,TypeError,ZeroDivisionError,IndexError) as exc:
        return {'status':'FAIL','checks':0,'errors':['Malformed inverse report:'+type(exc).__name__+':'+str(exc)],'physical_validation':False,'formal_proof_checker':False,'operating_authority':'none'}

def _check(report,protocol,registered):
    errors=[];count=0;curve_count=0;outcomes=Counter()
    def require(ok,label):
        nonlocal count
        count+=1
        if not ok:errors.append(label)
    def status(lo,hi):return 'NO_ADMISSIBLE_WATER_PRESSURE' if hi<0 else 'ADMISSIBLE_FOR_ALL_ENCLOSED_COMPOSITIONS' if lo>=0 else 'COMPOSITION_BOX_STRADDLES_ZERO_WATER_PRESSURE'
    require(len(report['cases'])==len(registered)==6,'complete six-case coverage')
    require([(c['input']['observation_id'],c['input']['kij']) for c in report['cases']]==[(c['observation_id'],c['kij']) for c in registered],'ordered source coverage')
    for key in ['independent_holdout','source_or_model_parameters_fitted','measurement_uncertainty_propagated','physical_validation','physical_accuracy_certified','formal_proof_checker']:require(report[key] is False,'unpromoted '+key)
    require(report['new_observations']==0 and report['operating_authority']=='none','no new observation or authority')
    require(report['proof_limits']==protocol['limits'],'complete limitations')
    for case,row in zip(report['cases'],registered):
        name=row['observation_id']+'/'+row['kij'];r=case['inverse'];P,K,N,y=map(F,[row['total_P_Pa_exact'],row['reported_mean_Pa_exact'],row['frozen_numerator_Pa_exact'],row['frozen_vapor_O2_fraction_exact']]);xl,xh=map(F,row['liquid_O2_interval_exact']);phi=F(r['frozen_pure_O2_fugacity_scalar_exact']);water=F(r['frozen_water_pressure_Pa_exact'])
        require(case['input']==row,name+': exact source input')
        require(all(case[k] is False for k in ['original_source_reduction_reconstructed','physical_validation','source_or_model_parameters_fitted']),name+': scope')
        require(0<xl<=xh<1 and P>0 and K>0 and N>0 and 0<y<1,name+': positive domain')
        require(phi>0 and phi*P*y==N and water==P*(1-y) and 0<water<P,name+': frozen processing scalars')
        require(r['composition_interval_exact']==row['liquid_O2_interval_exact'] and F(r['frozen_numerator_Pa_exact'])==N and F(r['frozen_vapor_O2_fraction_exact'])==y,name+': input readback')
        boxes={k:tuple(map(F,v)) for k,v in r.items() if k.endswith('_exact') and isinstance(v,list)}
        for k,(lo,hi) in boxes.items():require(lo<=hi,name+': ordered '+k)
        lo,hi=boxes['frozen_processing_proxy_Pa_exact'];require(lo*xh==hi*xl==N,name+': inverse composition proxy')
        a,b=boxes['proxy_minus_reported_relative_exact'];require((a+1)*K==lo and (b+1)*K==hi,name+': source-relative proxy')
        a,b=boxes['required_fugacity_multiplier_at_frozen_water_exact'];require(a*N==K*xl and b*N==K*xh,name+': fixed-water factor')
        a,b=boxes['required_fugacity_at_frozen_water_exact'];require(a*P*y==K*xl and b*P*y==K*xh,name+': fixed-water fugacity')
        wl,wh=boxes['required_water_pressure_at_frozen_fugacity_Pa_exact'];require(phi*(P-wl)==K*xh and phi*(P-wh)==K*xl,name+': inverse pressure identities')
        require(wh<P and r['water_only_status']==status(wl,wh),name+': water-only domain classification');outcomes[r['water_only_status']]+=1
        a,b=boxes['water_pressure_shift_from_frozen_Pa_exact'];require(a+water==wl and b+water==wh,name+': required pressure shift')
        a,b=boxes['maximum_proxy_over_nonnegative_water_Pa_exact'];require(a*xh==b*xl==phi*P,name+': maximum water-only proxy')
        a,b=boxes['minimum_fugacity_over_nonnegative_water_exact'];require(a*P==K*xl and b*P==K*xh,name+': minimum fugacity')
        a,b=boxes['minimum_fugacity_multiplier_over_nonnegative_water_exact'];require(a*N==K*xl*y and b*N==K*xh*y,name+': minimum multiplier')
        require([v['fugacity_multiplier_exact'] for v in r['joint_tradeoff']]==[str(F(v)) for v in protocol['fugacity_multipliers_exact']],name+': complete tradeoff grid')
        for point in r['joint_tradeoff']:
            curve_count+=1;mult=F(point['fugacity_multiplier_exact']);a,b=map(F,point['required_water_pressure_Pa_exact'])
            require(mult>0 and a<=b<P and mult*phi*(P-a)==K*xh and mult*phi*(P-b)==K*xl,name+': joint inverse identity')
            require(point['water_pressure_status']==status(a,b),name+': joint pressure domain')
    return {'status':'PASS' if not errors else 'FAIL','checks':count,'case_count':len(report['cases']),'joint_tradeoff_points':curve_count,'water_only_outcomes':dict(sorted(outcomes.items())),'errors':errors,'parent_phase_proofs_reused_not_recomputed':True,'independent_arithmetic':'Exact rational cross-multiplied source-reduction identities;does not call primary interval/reduction functions.','physical_validation':False,'formal_proof_checker':False,'operating_authority':'none'}
