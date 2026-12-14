"""Fit KKT cross-check and independent full-record prediction/metric audit."""

import hashlib
import importlib.util
from decimal import Decimal as D,localcontext
import reference
import model
import study

spec=importlib.util.spec_from_file_location('monotone_legacy_reference',study.PARENT/'reference.py')
old_reference=importlib.util.module_from_spec(spec);spec.loader.exec_module(old_reference)


def check_fit(fitted,p):
    access=[];source=study.cell('B0025',p['training_cells'],access,p);errors=[];references={};checks=0
    if fitted['source_access']!=access or fitted['training_source']!=study.data.metadata(source) or set(fitted['models'])!=set(p['new_arms']):raise ValueError('fit source/arm identity differs')
    with localcontext() as ctx:
        ctx.prec=80
        for arm in p['new_arms']:
            tau=None if arm=='monotone_rint' else p['tau_s'];ref=reference.solve(source['records'],tau);references[arm]=ref;actual=fitted['models'][arm]
            beta=actual['chosen']['coefficients']
            if len(beta)!=len(ref['coefficients']) or actual['training_records']!=28 or actual['training_samples']!=16310 or actual['tau_s']!=tau:raise ValueError('fit dimension/count/tau differs')
            if actual['unobserved_columns_fixed_zero']!=ref['unobserved_columns_fixed_zero'] or actual['faces_attempted']!=ref['faces_attempted'] or sum(actual['face_counts'].values())!=actual['faces_attempted']:raise ValueError('fit face coverage differs')
            for a,b in zip(beta,ref['coefficients']):
                if D(a)<0 or abs(D(a)-D(b))>D(p['audit_tolerances']['coefficient_absolute']):errors.append('coefficient:'+arm)
                checks+=1
            if abs(D(actual['chosen']['macro_training_MSE_V2'])-D(ref['macro_training_MSE_V2']))>D(p['audit_tolerances']['MSE_V2']):errors.append('training_MSE:'+arm)
            if D(actual['chosen']['macro_training_MSE_V2'])>D(actual['zero_model_MSE_V2']):errors.append('worse_than_zero:'+arm)
            checks+=2
    return {'status':'FAIL' if errors else 'PASS','numeric_comparisons':checks,'errors':errors,'reference_fits':references,'source_access':access,
            'training_only':True,'primary_numeric_code_used_for_reference_fits':False,'shared_source_decoder_and_written_design':True}


def check_evaluation(report,fitted,p):
    expected=set(p['scoring_cells']);identities=[c['cell_id'] for c in report['cases']]
    if len(identities)!=4 or set(identities)!=expected or report['status']!='PASS' or report['record_arm_count']!=448:raise ValueError('complete accepted cell/record-arm matrix required')
    cases={c['cell_id']:c for c in report['cases']};specs=study.modelspecs(fitted);checks=predictions=records=0;errors=[];access=[]
    with localcontext() as ctx:
        ctx.prec=80
        def compare(actual,target,key):
            nonlocal checks
            tolerance=D(p['audit_tolerances']['MSE_V2' if key in ('MSE_V2','macro_MSE_V2') else 'energy_Wh' if key.endswith('energy_Wh') else 'other_metric_absolute'])
            if abs(D(str(actual))-D(target))>tolerance:errors.append('metric:'+key)
            checks+=1
        for name in p['scoring_cells']:
            source=study.cell(name,p['scoring_cells'],access,p);actual=cases[name]
            if actual['source']!=study.data.metadata(source) or set(actual['scores'])!=set(specs):raise ValueError('source/arm identity differs')
            for arm,(beta,tau,kind) in specs.items():
                scores=actual['scores'][arm]
                if len(scores['rows'])!=28:raise ValueError('record omitted')
                ref=reference.score(source['records'],beta,tau,fitted['models'][arm]['training_charge_domain_Ah']) if kind=='new' else old_reference.score(source['records'],beta,tau)
                for r,row,target in zip(source['records'],scores['rows'],ref['rows']):
                    if row['cell_id']!=name or row['operation_index']!=r['operation_index'] or row['discharge_index']!=r['discharge_index'] or row['scored_samples']!=len(r['t'])-1:raise ValueError('record identity/sample count differs')
                    primary=model.predict(r['t'],r['i'],r['v'][0],beta,tau) if kind=='new' else model.legacy.predict(r,beta,tau)
                    digest=hashlib.sha256(('\n'.join(format(v,'.17g') for v in primary)+'\n').encode()).hexdigest()
                    if digest!=row['prediction_sha256']:raise ValueError('reported prediction hash differs')
                    for a,b in zip(primary,target['predictions']):
                        if abs(D.from_float(a)-b)>D(p['audit_tolerances']['prediction_V']):errors.append('prediction:'+arm)
                        predictions+=1
                    for key,value in target.items():
                        if key=='predictions':continue
                        if key=='scored_charge_domain_extrapolation_samples':
                            if row[key]!=value:raise ValueError('extrapolation diagnostic differs')
                            checks+=1
                        else:compare(row[key],value,key)
                    records+=1
                for key,value in ref.items():
                    if key=='rows':continue
                    if key=='scored_charge_domain_extrapolation_samples':
                        if scores[key]!=value:raise ValueError('extrapolation aggregate differs')
                        checks+=1
                    else:compare(scores[key],value,key)
            for key,value in study.derived(actual['scores'],p).items():
                if actual[key]!=value:raise ValueError('derived diagnostics differ:'+key)
            print(__import__('json').dumps({'cell_audited':name,'prediction_comparisons':predictions,'metric_comparisons':checks}),flush=True)
        if report['source_access']!=access:raise ValueError('evaluation source access differs')
        target=[cases[name] for name in p['relative_target_comparison_cells']]
        outcome='MET' if all(D(c['relative_macro_RMSE_reduction_vs_matching_quadratic']['monotone_rc'])>=D(p['diagnostics']['relative_RMSE_reduction_required_each_comparison_cell']) for c in target) else 'NOT_MET'
        if report['exploratory_relative_improvement_target']!=outcome:raise ValueError('target conclusion differs')
    if records!=448 or predictions!=261408:raise ValueError('full prediction/record-arm coverage differs')
    return {'status':'FAIL' if errors else 'PASS','record_arms_checked':records,'prediction_comparisons':predictions,'metric_comparisons':checks,'error_count':len(errors),
            'first_errors':errors[:100],'primary_numeric_code_used_for_reference_predictions':False,'primary_prediction_used_only_for_report_hash_and_numeric_comparison':True,
            'shared_source_decoder_and_written_design':True,'independent_physical_validation':False}
