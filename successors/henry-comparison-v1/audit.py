"""Published rounding,independent Helmholtz trace limit and honest model errors."""
from decimal import Decimal as D,localcontext
import reference
import study


def check(report,card,protocol,pr):
    with localcontext(reference.context()):
        checks=0;errors=[];maxima={};state_refs={};comparison_refs=[];bench_refs=[]
        def require(ok,code):
            nonlocal checks
            checks+=1
            if not ok:errors.append(code)
        def close(a,b,key):
            a,b=D(a),D(b);gap=abs(a-b)/max(D(1),abs(b));maxima[key]=max(maxima.get(key,D(0)),gap)
            require(a.is_finite() and b.is_finite() and gap<=D('1e-24'),key)
        require(report.get('external_empirical_correlation_comparison') is True,'comparison_identity')
        for key in ['raw_measurement_holdout','parameters_fitted','empirical_validation','finite_composition_phase_equilibrium_validated']:
            require(report.get(key) is False,'proof_limits')
        require(report.get('proof_limits')==protocol['proof_limits'] and report.get('control_authority')=='none','proof_limits')
        require(report.get('official_source_sha256')==study.sha((study.HERE/'sources/HenGuide.pdf').read_bytes()),'source_PDF_identity')
        require(report.get('units')=={'Henry_constant':'Pa','source_program_log':'ln(kH/1GPa)','relative_error':'dimensionless','pressure':'Pa','temperature':'K'},'unit_conventions')
        require(len(report['program_checks'])==len(card['benchmarks'])==8,'program_check_coverage')
        for row,b in zip(report['program_checks'],card['benchmarks']):
            value=reference.correlation(b['T_K'],b['solute'],card)
            require(row['case']==b,'published_check_identity')
            for key in value:close(row['result'][key],value[key],'reference_'+key)
            delta=value['ln_kH_over_1GPa']-D(b['ln_kH_over_1GPa'])
            close(row['deviation_from_printed_center'],delta,'public_rounding_deviation')
            require(abs(delta)<=D(card['benchmark_half_last_place']) and row['within_printed_rounding'] is True,'public_rounding')
            bench_refs.append({'case':b,'ln_kH_over_1GPa':value['ln_kH_over_1GPa'],'deviation_from_printed_center':delta})
        variants=study.interactions();expected=[(T,key) for T in protocol['temperatures_K'] for key in variants]
        require(len(report['states'])==len(expected)==21,'state_coverage')
        for row,(T,key) in zip(report['states'],expected):
            try:
                require(row['id']==T+'/'+key and row['temperature_K']==T and row['interaction_id']==key,'state_identity')
                require('retained_failure' not in row,'retained_state_failure')
                P=reference.correlation(T,'H2_g',card)['p_sat_Pa']
                close(row['pressure_Pa'],P,'matched_saturation_pressure')
                ref=reference.limit(T,P,pr,variants[key]);point=row['point'];rp=ref['point']
                stable=[i for i,r in enumerate(rp['roots']) if r['mechanically_stable']]
                require(len(stable)>=2 and rp['roots'][stable[-1]]['Z']-rp['roots'][stable[0]]['Z']>D('1e-8'),'distinct_water_branches')
                require(len(point['roots'])==len(rp['roots']),'all_physical_water_roots')
                require(point['dense_root_index']==stable[0] and point['dilute_root_index']==stable[-1],'branch_selection')
                for a,b in zip(point['roots'],rp['roots']):
                    require(a['mechanically_stable']==b['mechanically_stable'],'mechanical_classification')
                    close(a['Z'],b['Z'],'water_Z');close(a['v_m3_mol'],b['v_m3_mol'],'water_volume')
                    close(a['ln_phi_water'],b['ln_phi'][2],'water_fugacity')
                    for v,w in zip(a['ln_phi_solutes_infinite_dilution'],b['ln_phi'][:2]):close(v,w,'trace_fugacity')
                    close(b['pressure_from_A_Pa'],P,'Helmholtz_pressure')
                offset=rp['roots'][stable[0]]['ln_phi'][2]-rp['roots'][stable[-1]]['ln_phi'][2]
                close(point['water_ln_fugacity_dense_minus_dilute'],offset,'water_coexistence_mismatch')
                for i in range(2):
                    close(point['kH_Pa'][i],ref['kH_Pa'][i],'PR_Henry')
                    close(point['ln_kH_over_1GPa'][i],ref['ln_kH_over_1GPa'][i],'PR_log_Henry')
                state_refs[row['id']]={'pressure_Pa':P,**ref,'water_coexistence_log_mismatch':offset}
            except Exception as exc:require(False,'state_failure:'+T+'/'+key+':'+type(exc).__name__+':'+str(exc))
        expected_rows=[(T,key,gas) for T,key in expected for gas in protocol['solutes']]
        require(len(report['comparisons'])==len(expected_rows)==42,'comparison_coverage')
        for row,(T,key,gas) in zip(report['comparisons'],expected_rows):
            try:
                expected_case={'id':T+'/'+key+'/'+gas,'state_id':T+'/'+key,'temperature_K':T,'interaction_id':key,'solute':gas}
                require(row['case']==expected_case,'comparison_case_identity')
                require('retained_failure' not in row,'retained_comparison_failure')
                ref=reference.correlation(T,gas,card);model=state_refs[T+'/'+key];index=protocol['solutes'].index(gas)
                for field,value in ref.items():close(row['reference'][field],value,'reference_'+field)
                close(row['PR_kH_Pa'],model['kH_Pa'][index],'comparison_PR_Henry')
                close(row['PR_ln_kH_over_1GPa'],model['ln_kH_over_1GPa'][index],'comparison_PR_log_Henry')
                ratio=model['ln_kH_over_1GPa'][index]-ref['ln_kH_over_1GPa'];relative=ratio.exp()-1
                close(row['ln_PR_over_reference'],ratio,'signed_log_error')
                close(row['relative_PR_minus_reference'],relative,'signed_relative_error')
                close(row['log_deviation_divided_by_reported_fit_RMS'],ratio/D(card['solutes'][gas]['reported_high_T_ln_kH_RMS']),'descriptive_RMS_scale')
                status='WITHIN_AUTHORED_20PCT_REFERENCE_SCREEN' if abs(relative)<=D('.20') else 'OUTSIDE_AUTHORED_20PCT_REFERENCE_SCREEN'
                require(row['reference_screen']==status,'honest_reference_screen')
                previous=None;finite=[]
                for epsilon in protocol['finite_dilution_epsilons']:
                    value=reference.finite_dilution(T,model['pressure_Pa'],index,epsilon,pr,variants[key])
                    error=abs(value-model['ln_kH_over_1GPa'][index])
                    require(error<=1000*D(epsilon),'finite_dilution_limit')
                    if previous is not None:require(error<=D('.02')*previous+D('1e-40'),'finite_dilution_refinement')
                    finite.append({'epsilon':epsilon,'ln_kH_over_1GPa':value,'absolute_log_limit_error':error});previous=error
                comparison_refs.append({'id':expected_case['id'],'reference':ref,'PR_kH_Pa':model['kH_Pa'][index],
                                        'signed_relative_error':relative,'signed_log_error':ratio,'finite_dilution':finite,'reference_screen':status})
            except Exception as exc:require(False,'comparison_failure:'+T+'/'+key+'/'+gas+':'+type(exc).__name__+':'+str(exc))
        rows={r['case']['id']:r for r in report['comparisons'] if 'retained_failure' not in r}
        state_rows={r['id']:r for r in report['states'] if 'point' in r}
        for T in protocol['temperatures_K']:
            for gas in protocol['solutes']:
                if T+'/zero/'+gas not in rows:
                    require(False,'missing_control_baseline');continue
                base=rows[T+'/zero/'+gas]['PR_ln_kH_over_1GPa']
                inactive=['H2-O2-minus','H2-O2-plus']+(['O2-H2O-minus','O2-H2O-plus'] if gas=='H2_g' else ['H2-H2O-minus','H2-H2O-plus'])
                for key in inactive:require(rows.get(T+'/'+key+'/'+gas,{}).get('PR_ln_kH_over_1GPa')==base,'exact_inactive_pair_control')
            if T+'/zero' not in state_rows:
                require(False,'missing_solvent_baseline');continue
            base=state_rows[T+'/zero']['point']['roots']
            for key in variants:
                if T+'/'+key not in state_rows:
                    require(False,'missing_solvent_control');continue
                roots=state_rows[T+'/'+key]['point']['roots']
                require([r['Z'] for r in roots]==[r['Z'] for r in base],'exact_solvent_control')
        return {'status':'PASS' if not errors else 'FAIL','checks':checks,'errors':errors,'maximum_scaled_gaps':maxima,
                'program_references':bench_refs,'state_references':state_refs,'comparison_references':comparison_refs,
                'empirical_validation':False,'raw_measurement_holdout':False,'parameters_fitted':False,
                'finite_composition_phase_equilibrium_validated':False,'control_authority':'none',
                'independence':'Distinct correlation arithmetic and physical-volume Helmholtz amount derivatives plus finite-dilution limit;shared source coefficients,EOS assumptions and primitive disclosed.'}
