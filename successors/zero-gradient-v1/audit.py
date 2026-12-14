"""Separate Decimal root/potential and rational recovery-geometry readback."""
import argparse
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import hashlib
import json
from math import comb
import record

def need(value,label):
    if not value: raise ValueError(label)
def dec(value):
    x=Q(value); return D(x.numerator)/D(x.denominator)
def free(x,w): return x*x.ln()+(1-x)*(1-x).ln()+w*x*(1-x)
def inside(value,pair): return dec(pair[0])<=value<=dec(pair[1])


def verify(report,p,pin):
    parent,bulk=record.sources(); profiles={str(x['w']):x for x in bulk['profiles']}
    points={(str(x['w']),str(x['x'])):x for x in bulk['states']}
    need(report['version']==record.VERSION and report['freeze_sha256']==pin and report['status']=='PASS','header differs')
    need(report['proof']==p['proof'] and report['limits']==p['limits'],'theory boundary differs')
    for field in ['physical_validation','finite_positive_b_global_phase_map_solved','stationary_optimizer_computed','physical_interface_width_identified']:
        need(report[field] is False,field+' asserted')
    need(report['new_measurements']==0 and report['operating_authority']=='none','empirical/authority boundary differs')
    need(report['source_states_sha256']==hashlib.sha256(record.encoded(parent['source_rows'])).hexdigest(),'old state digest differs')
    need([r['view_id'] for r in report['views']]==[v['view_id'] for v in parent['views']],'complete view coverage differs')
    # Independent coefficient algebra: S'=30 t^2(1-t)^2. Integrate its square
    # from the binomial expansion, rather than importing primary polynomials.
    gradient=900*sum((Q((-1)**j*comb(4,j),j+5) for j in range(5)),Q(0))
    expected_geometry={'S_coefficients':['0','0','0','10','-15','6'],'integral_S':'1/2',
        'integral_Sprime_squared':str(gradient),'Sprime_endpoint_values':['0','0'],
        'Ssecond_endpoint_values':['0','0'],'nonnegative_derivative_factorization':'30*t^2*(1-t)^2'}
    need(gradient==Q(10,7) and report['geometry_card']==expected_geometry,'quintic geometry differs')
    roots={}; energy_checks=0; curve_cursor=0
    with localcontext() as ctx:
        ctx.prec=80
        for wstr,profile in profiles.items():
            w=dec(wstr)
            if w<=2: continue
            lo,hi=D('1e-12'),D('0.499999999999')
            for _ in range(180):
                a=(lo+hi)/2; mu=(a/(1-a)).ln()+w*(1-2*a)
                if mu<0: lo=a
                else: hi=a
            a=(lo+hi)/2
            need(inside(a,profile['binodal'][0]),'independent binodal outside source')
            need(inside(free(a,w),profile['minimum_certificate']['minimum_free_energy']),'independent minimum outside source')
            roots[wstr]=a
        for row,view in zip(report['views'],parent['views'],strict=True):
            wq,mq=Q(view['w']),Q(view['mean']); w,m=dec(wq),dec(mq); point=points[(str(wq),str(mq))]
            h=1/(mq-mq*mq)-2*wq
            mixed=wq>2 and roots[str(wq)]<m<1-roots[str(wq)]
            need(row['w']==str(wq) and row['mean']==str(mq) and row['curvature']==str(h),'view parameters differ')
            need(mixed==(point['location']=='TWO_PHASE_LEVER_RULE'),'independent hull classification differs')
            status='INFIMUM_NOT_ATTAINED' if mixed else 'UNIFORM_UNIQUE_GLOBAL_MINIMUM'
            need(row['H1_attainment']==status,'H1 attainment differs')
            need(row['measurable_attainment']==('TWO_VALUED_MIXTURE' if mixed else 'UNIFORM_UNIQUE_GLOBAL_MINIMUM'),'measurable class differs')
            local='NOT_LOCAL_MINIMUM' if h<0 else 'STRICT_LOCAL_UNIFORM_MINIMUM' if h>0 else 'CRITICAL_STRICT_GLOBAL_MINIMUM' if wq==2 and mq==Q(1,2) else 'NOT_LOCAL_MINIMUM_CUBIC'
            need(row['local_uniform_status']==local,'zero-stiffness local classification differs')
            need(row['infimum_interval']==list(map(str,point['equilibrium_free_energy'])),'source infimum box differs')
            need(inside(free(roots[str(wq)],w) if mixed else free(m,w),row['infimum_interval']),'independent energy outside infimum box'); energy_checks+=1
            need(row['source_state_ids']==[r['case_id'] for r in parent['source_rows'] if r['w']==view['w'] and r['mean']==view['mean']],'source state membership differs')
            ids=[]
            if mixed:
                alpha=point['alpha_fraction']; a=profiles[str(wq)]['binodal'][0]
                cap=2*min(alpha[0],1-alpha[1]); center=points[(str(wq),'1/2')]['homogeneous_free_energy']
                Bhi=center[1]-point['equilibrium_free_energy'][0]; coefficient=Bhi+5*(1-2*a[0])**2/63
                need(row['binodal_lower_interval']==list(map(str,a)) and row['low_phase_fraction_interval']==list(map(str,alpha)),'root/fraction boxes differ')
                need(row['width_cap_lower']==str(cap) and row['barrier_upper']==str(Bhi) and row['recovery_coefficient_upper']==str(coefficient),'recovery bound differs')
                true_a=roots[str(wq)]; fraction=(1-true_a-m)/(1-2*true_a)
                need(inside(fraction,alpha) and dec(cap)<=2*min(fraction,1-fraction),'independent inventory cap differs')
                true_coefficient=free(D('0.5'),w)-free(true_a,w)+D(5)*(1-2*true_a)**2/63
                need(true_coefficient<dec(coefficient),'recovery coefficient not outward')
                for k in p['width_steps']:
                    curve=report['recovery_curves'][curve_cursor]; curve_cursor+=1
                    tau=cap/2**k; identifier=view['view_id']+':k'+str(k); ids.append(identifier)
                    expected={'curve_id':identifier,'view_id':view['view_id'],'width_step':k,'width':str(tau),'b':str(tau**2),
                        'low_plateau_length_interval':[str(x-tau/2) for x in alpha],
                        'high_plateau_length_interval':[str(1-alpha[1]-tau/2),str(1-alpha[0]-tau/2)],
                        'inventory_residual':'0','energy_excess_above_bulk_infimum_upper':str(tau*coefficient),
                        'status':'ADMISSIBLE_RECOVERY_UPPER_BOUND','stationary_profile':False}
                    need(curve==expected,'recovery curve/units/inventory differs')
                    t=dec(tau); left=fraction-t/2; right=1-fraction-t/2
                    need(left>0 and right>0,'negative plateau length')
                    need(abs(true_a*left+(1-true_a)*right+t/2-m)<D('1e-70'),'independent conserved inventory differs')
            need(row['recovery_curve_ids']==ids,'curve membership differs')
        need(curve_cursor==len(report['recovery_curves']),'extra recovery curve')
        expected_boundaries=[]
        for wstr,profile in profiles.items():
            w=dec(wstr)
            if w<=2: continue
            root=(1-2/w).sqrt()
            for side,mean,box in [('lower',(1-root)/2,profile['spinodal'][0]),('upper',(1+root)/2,profile['spinodal'][1])]:
                sign=1 if side=='lower' else -1
                bounds=sorted(sign*(2*x-1)/(8*x*x*(1-x)*(1-x)) for x in box)
                need(bounds[1]<0 and inside(mean,box),'spinodal negative-cubic boundary differs')
                expected_boundaries.append({'w':wstr,'side':side,'mean_interval':list(map(str,box)),
                    'exact_root_definition':'m*(1-m)=1/(2*w)','second_mode_sign':sign,
                    'cubic_energy_coefficient_interval':list(map(str,bounds)),'H1_local_uniform_status':'NOT_LOCAL_MINIMUM_CUBIC'})
        need(report['spinodal_boundaries']==expected_boundaries,'boundary cohort differs')
        need(len(report['critical_curves'])==len(p['critical_amplitudes']),'critical curve count differs')
        for row,token in zip(report['critical_curves'],p['critical_amplitudes'],strict=True):
            a=Q(token); need(row['amplitude']==str(a) and row['quartic_lower_bound']==str(a**4/2),'critical curve identity differs')
            # Independent positive entropy recurrence, with a tighter ninth-term
            # lower sum and a sharper geometric remainder after ten terms.
            term=a*a; total=Q(0)
            for k in range(1,11):
                if k>=2: total+=term
                term*=Q(2*k*(2*k-1),(k+1)**2)*a*a
            upper=total+term/(1-4*a*a)
            low,high=map(Q,row['energy_interval'])
            need(a**4/2<=low<=total<=upper<=high,'critical positive-series enclosure differs')
    counts={'parameter_views':147,'source_states_preserved':1470,
        'zero_gradient_H1_statuses':dict(Counter(r['H1_attainment'] for r in report['views'])),
        'local_uniform_statuses':dict(Counter(r['local_uniform_status'] for r in report['views'])),
        'recovery_curves':curve_cursor,'spinodal_cubic_boundaries':len(expected_boundaries),'critical_finite_curves':3}
    need(report['counts']==counts,'full matrix counts differ')
    return {'status':'PASS','parameter_views':147,'source_states_preserved':1470,'Decimal_infimum_checks':energy_checks,
        'independent_binodal_roots':len(roots),'recovery_curves_checked':curve_cursor,'spinodal_cubic_boundaries':8,
        'critical_series_checks':3,'primary_model_imported':False,'formal_proof_checker':False,'physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['capture','replay']); p.add_argument('--freeze-sha256',required=True); p.add_argument('--study-sha256',required=True); p.add_argument('--audit-sha256'); a=p.parse_args()
    protocol=record.checked(a.freeze_sha256); need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study differs')
    if a.mode=='capture': record.exclusive(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    result=verify(record.load(record.HERE/'results/study.json'),protocol,a.freeze_sha256)
    result.update(freeze_sha256=a.freeze_sha256,study_sha256=a.study_sha256)
    need('model' not in __import__('sys').modules,'primary model imported')
    path=record.HERE/'results/audit.json'
    if a.mode=='capture': record.exclusive(path,result)
    else: need(record.sha(path)==a.audit_sha256 and path.read_bytes()==record.encoded(result),'exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':result},sort_keys=True))
