"""Source-bound independent binary coexistence and decomposition audit."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import binary as b
import reference as r


def check(report,protocol,pr,iapws,admissions):
    count=0;errors=[];refs=[];maximum={}
    def gate(ok,label):
        nonlocal count
        count+=1
        if not ok:errors.append(label)
    def close(a,c,tol,label):
        gap=abs(D(a)-D(c))/max(D(1),abs(D(a)),abs(D(c)));maximum[label]=max(maximum.get(label,D(0)),gap);gate(gap<=D(tol),label)
    cases=report.get('cases',[]);expected={(row['id'],k) for row in admissions for k in protocol['O2_water_interactions']}
    gate(len(cases)==len(expected)==6 and {(c.get('observation_id'),c.get('kij')) for c in cases}==expected,'complete_six_cases')
    with localcontext(r.phase.context()):
        for case in cases:
            if 'retained_failure' in case:gate(False,'retained_primary_failure');continue
            try:
                source=next(x for x in admissions if x['id']==case['observation_id']);T,P=(b.dec(source[key]) for key in ['nominal_T_K_exact','total_P_Pa_exact']);k=case['kij']
                gate(D(case['nominal_T_K'])==T and D(case['total_P_Pa'])==P,'source_conditions');sol=case['solution'];x,y=map(D,[sol['liquid_O2_fraction'],sol['vapor_O2_fraction']])
                gate(0<x<D('.2') and D('.05')<y<D('.99') and y-x>D('.01'),'nontrivial_two_phase_composition')
                L,V=r.branch(T,P,x,pr,k,True),r.branch(T,P,y,pr,k,False)
                f=[x.ln()+L['ln_phi'][1]-y.ln()-V['ln_phi'][1],(1-x).ln()+L['ln_phi'][2]-(1-y).ln()-V['ln_phi'][2]]
                for value in f:gate(abs(value)<D(protocol['gates']['log_fugacity_residual']),'two_active_fugacity_equalities')
                for src,other in [(sol['liquid'],L),(sol['vapor'],V)]:
                    gate(src['mechanically_stable'] is True and src['index']==other['index'],'mechanical_phase_branch')
                    gate(len(src['point']['roots'])==len(other['point']['roots']),'all_endpoint_roots')
                    for a,c in zip(src['point']['roots'],other['point']['roots']):
                        close(a['Z'],c['Z'],'1e-40','independent_Z')
                        for i in [1,2]:close(a['ln_phi'][i],c['ln_phi'][i],'1e-40','independent_partial_coefficients')
                independent=r.solve(lambda q,dense:r.branch(T,P,q,pr,k,dense),protocol['independent_seed'])
                for key in ['liquid_O2_fraction','vapor_O2_fraction']:close(sol[key],independent[key],protocol['gates']['composition_gap'],'two_solver_compositions')
                psat=b.parent.henry.correlation(T,'O2_g',iapws)['p_sat_Pa'];diag=r.diagnostic(T,P,pr,k,independent,psat,protocol['TPD_grid'])
                d=case['diagnostics']['decomposition']
                for key in ['infinite_liquid_kH_Pa','apparent_source_like_k_Pa','log_apparent_over_infinite']:close(d[key],diag[key],'1e-40','independent_'+key)
                keys=['log_finite_concentration_factor','log_pure_over_mixture_vapor_factor','log_Dalton_over_equilibrium_y_factor']
                for key,value in zip(keys,diag['log_factors']):close(d[key],value,'1e-40','factor_decomposition')
                gate(abs(D(d['factorization_log_residual']))<D('1e-45'),'factorization_closure')
                close(sum(D(d[key]) for key in keys),D(d['log_apparent_over_infinite']),'1e-40','factor_sum_readback')
                close(case['nominal_apparent_minus_reported_relative'],D(diag['apparent_source_like_k_Pa'])/b.dec(source['reported_k_Pa_exact'])-1,'1e-40','nominal_reported_mean_difference')
                screens=case['diagnostics']['finite_common_plane_screens'];gate(len(screens)==len(diag['finite_common_plane_screens']),'all_common_plane_samples')
                for a,c in zip(screens,diag['finite_common_plane_screens']):
                    gate(a['O2_fraction_exact']==c['O2_fraction_exact'] and a['root_index']==c['root_index'],'common_plane_sample_identity');close(a['TPD_over_RT'],c['TPD_over_RT'],'1e-40','common_plane_readback')
                close(case['diagnostics']['minimum_sampled_TPD_over_RT'],diag['minimum_sampled_TPD_over_RT'],'1e-40','sampled_TPD_minimum')
                parcel=case['diagnostics']['constructed_parcel'];beta=F(parcel['vapor_fraction_exact']);bulk=list(map(F,parcel['bulk_amounts_exact']));liquid=list(map(F,parcel['liquid_amounts_exact']));vapor=list(map(F,parcel['vapor_amounts_exact']))
                gate(beta==F(1,2) and sum(liquid)==1-beta and sum(vapor)==beta and sum(bulk)==1,'exact_constructed_phase_totals')
                for i in range(3):gate(liquid[i]+vapor[i]==bulk[i],'exact_constructed_species_balance')
                gate(liquid[0]==vapor[0]==bulk[0]==0,'hydrogen_absent')
                gate(liquid[1]/(1-beta)==F(sol['liquid_O2_fraction']) and vapor[1]/beta==F(sol['vapor_O2_fraction']),'exact_compositions_in_parcel')
                gate(case['diagnostics']['global_phase_equilibrium_certified'] is False and d['source_original_reduction_reproduced'] is False,'no_phase_or_source_promotion')
                refs.append(dict(observation_id=source['id'],kij=k,independent_solution=independent,independent_diagnostics=diag))
            except (KeyError,IndexError,ValueError,ArithmeticError) as exc:gate(False,'case_refused:'+type(exc).__name__+':'+str(exc))
        for name in ['empirical_validation','parameters_fitted','raw_measurement_holdout','source_original_reduction_reproduced','global_phase_equilibrium_certified','temperature_scale_corrected']:
            gate(report.get(name) is False,'unsupported_claim:'+name)
        gate(report.get('control_authority')=='none','no_operation_authority')
    return dict(status='PASS' if not errors else 'FAIL',checks=count,errors=errors,reference_cases=refs,maximum_scaled_gaps=maximum,
                independence='Logit Newton with closed Z-root fugacity coefficients versus relaxed K-ratio fixed point with volume roots and extensive Helmholtz derivatives. Shared PR parameters,source conditions and thermodynamic model are disclosed.',empirical_validation=False,global_phase_equilibrium_certified=False)
