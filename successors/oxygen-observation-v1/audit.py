"""Independent published-mean and pressure-diagnostic audit."""
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import reference as r


def check(report,source,protocol,pr,iapws,interactions):
    checks=0;errors=[];maximum={};references=[];dilutions=[]
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    def close(a,b,tol,label):
        gap=abs(D(a)-D(b))/max(D(1),abs(D(a)),abs(D(b)));maximum[label]=max(maximum.get(label,D(0)),gap);gate(gap<=D(tol),label)
    with localcontext(r.henry.context()):
        admissions=report['observation_admission'];gate(len(admissions)==len(source['water_mean_rows'])==26,'all_source_means_retained')
        admitted=[]
        for i,(row,raw) in enumerate(zip(admissions,source['water_mean_rows']),1):
            v=r.converted(raw);gate(row['reported_row']==raw and row['source_row']==i and row['id']=='Cramer1982-water-'+str(i).zfill(2),'source_row_identity')
            for k,key in [('T','nominal_T_K_exact'),('P','total_P_Pa_exact'),('k','reported_k_Pa_exact')]:gate(F(v[k])==F(row[key]),'exact_source_unit_conversion')
            eligible=500<=v['T']<=600 and 10000<=v['P']<=12500000
            gate(row['calculation_status']==('NOMINAL_REFERENCE_ONLY' if eligible else 'OUTSIDE_EXISTING_KERNEL_DOMAIN'),'domain_admission')
            gate(row['validation_admitted'] is False and row['independent_reference_holdout'] is False,'no_validation_promotion')
            if eligible:admitted.append(row)
        gate([x['source_row'] for x in admitted]==protocol['eligible_source_rows'],'registered_source_rows')
        expected={(row['id'],key) for row in admitted for key in interactions}
        gate(len(report['comparisons'])==len(expected)==14 and {(x['observation_id'],x['interaction_id']) for x in report['comparisons']}==expected,'comparison_coverage')
        states={x['id']:x for x in report['states']};expected_ids=set();state_references={}
        for out in report['comparisons']:
            row=next(x for x in admitted if x['id']==out['observation_id']);v=r.converted(row['reported_row']);kij=interactions[out['interaction_id']]
            identity=row['id']+'/'+out['interaction_id'];expected_ids.add(identity+'/nominal');expected_ids.add(identity+'/saturation')
            main=states[identity+'/nominal'];sat=states[identity+'/saturation'];ref=r.pressure_point(v['T'],v['P'],pr,kij)
            state_references[identity+'/nominal']=ref
            gate(D(main['T_K'])==v['T'] and D(main['P_Pa'])==v['P'],'reported_total_pressure_and_temperature')
            close(main['result']['PR_O2_kH_Pa'],ref['kH_Pa'][1],protocol['gates']['primary_reference_scaled_gap'],'PR_reference_mean_pressure')
            close(out['nominal_PR_kH_Pa'],ref['kH_Pa'][1],'1e-42','comparison_mean_pressure_binding')
            gate(D(out['nominal_T_K'])==v['T'] and D(out['total_P_Pa'])==v['P'],'comparison_condition_binding')
            close(out['reported_k_Pa'],v['k'],'1e-60','published_mean_binding')
            d=r.relative(ref['kH_Pa'][1],v['k']);close(out['nominal_comparison']['nominal_model_minus_reported_relative'],d,'1e-42','reported_mean_ratio')
            gate(out['nominal_comparison']['descriptive_screen']==('WITHIN_AUTHORED_SCREEN' if abs(d)<=D(protocol['descriptive_fractional_screen']) else 'OUTSIDE_AUTHORED_SCREEN'),'descriptive_screen')
            gate(out['nominal_comparison']['physical_model_error_established'] is False,'conditional_comparison_only')
            corr=r.henry.correlation(v['T'],'O2_g',iapws);close(sat['P_Pa'],corr['p_sat_Pa'],'1e-42','source_sat_pressure')
            close(out['IAPWS_kH_Pa_at_nominal_T'],corr['kH_Pa'],'1e-42','correlation_reference')
            satref=r.pressure_point(v['T'],corr['p_sat_Pa'],pr,kij)
            state_references[identity+'/saturation']=satref
            close(sat['result']['PR_O2_kH_Pa'],satref['kH_Pa'][1],'1e-42','PR_reference_saturation')
            close(out['PR_mean_pressure_over_PR_sat'],ref['kH_Pa'][1]/satref['kH_Pa'][1],'1e-42','PR_pressure_effect')
            close(out['nominal_reported_mean_over_IAPWS_sat'],v['k']/corr['kH_Pa'],'1e-42','reported_to_correlation_distinct_boundaries')
            offsets=[]
            for signT,signP in [(-1,-1),(-1,1),(1,-1),(1,1)]:
                name=identity+'/corner/'+str(signT)+'/'+str(signP);expected_ids.add(name);state=states[name]
                T=v['T']+signT*D(source['reported_instrument_maximum_errors']['temperature_C']);P=v['P']+signP*D(source['reported_instrument_maximum_errors']['total_pressure_MPa'])*D('1e6')
                gate(D(state['T_K'])==T and D(state['P_Pa'])==P,'registered_instrument_corner')
                point=r.pressure_point(T,P,pr,kij);state_references[name]=point
                close(state['result']['PR_O2_kH_Pa'],point['kH_Pa'][1],'1e-42','PR_reference_corner');offsets.append(point['kH_Pa'][1])
            for j,key in [(0,'minimum_corner_PR_kH_Pa'),(1,'maximum_corner_PR_kH_Pa')]:close(out[key],(min(offsets),max(offsets))[j],'1e-42','corner_summary')
            gate(out['corner_values_are_confidence_or_continuous_bounds'] is False,'corners_not_uncertainty_bounds')
            if out['interaction_id']=='zero':
                limits=[]
                for epsilon in protocol['trace_fractions']:
                    log=r.dilution(v['T'],v['P'],epsilon,pr,kij);limits.append(log)
                    dilutions.append(dict(observation_id=row['id'],epsilon=epsilon,finite_dilution_log=log,infinite_dilution_log=ref['ln_kH_over_1GPa'][1]))
                gaps=[abs(x-ref['ln_kH_over_1GPa'][1]) for x in limits]
                gate(all(a>b for a,b in zip(gaps,gaps[1:])) and gaps[-1]<D(protocol['gates']['finest_trace_log_error']),'finite_trace_limit')
            references.append(dict(observation_id=row['id'],interaction_id=out['interaction_id'],PR_kH_Pa=ref['kH_Pa'][1],nominal_relative_difference=d))
        gate(len(states)==84 and set(states)==expected_ids,'all_84_pressure_states')
        for state in states.values():
            point=state['result']['point'];roots=point['roots'];gate(roots[point['dense_root_index']]['mechanically_stable'] is True,'stable_dense_reference')
            independent=state_references[state['id']]['point']['roots'];gate(len(roots)==len(independent),'complete_physical_roots')
            for root,other in zip(roots,independent):
                gate(D(root['v_m3_mol'])>0 and D(root['Z'])>0,'physical_volume_root')
                close(root['Z'],other['Z'],'1e-42','independent_root_Z');close(root['v_m3_mol'],other['v_m3_mol'],'1e-42','independent_volume')
                gate(root['mechanically_stable']==other['mechanically_stable'],'independent_mechanical_stability')
        # Inactive pair cards must not manufacture independent oxygen predictions.
        for row in admitted:
            group=[x for x in report['comparisons'] if x['observation_id']==row['id']]
            zero=next(x for x in group if x['interaction_id']=='zero')['nominal_PR_kH_Pa']
            for out in group:
                k=interactions[out['interaction_id']]
                if D(k[1][2])==0:gate(out['nominal_PR_kH_Pa']==zero,'inactive_pairs_exact')
        for name in ['raw_measurement_holdout','empirical_validation','parameters_fitted','finite_phase_validation','source_vapor_reduction_reconstructed','temperature_scale_corrected']:
            gate(report[name] is False,'unsupported_claim:'+name)
        gate(report['distinct_published_means_compared']==2 and report['source_mean_count']==26 and report['control_authority']=='none','evidence_denominator')
    return dict(status='PASS' if not errors else 'FAIL',checks=checks,errors=errors,reference_comparisons=references,finite_dilution_controls=dilutions,
                maximum_scaled_gaps=maximum,independence='Exact source-unit selection and logarithmic ratios;physical-volume root isolation and extensive residual Helmholtz derivatives differ from closed Z-root Henry limit. Shared frozen EOS and source coefficients disclosed.',
                raw_measurement_holdout=False,empirical_validation=False)
