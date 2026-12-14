"""Independent Decimal fit/metric reconstruction and phase/source coverage."""
from collections import defaultdict
from decimal import Decimal as D
import hashlib
import data
import model
import reference

def guarded(fn):
    def check(*args):
        try:return fn(*args)
        except (KeyError,ValueError,TypeError,ZeroDivisionError,IndexError,ArithmeticError) as exc:return {'status':'FAIL','checks':0,'errors':['Malformed/failed numerical audit:'+type(exc).__name__+':'+str(exc)],'physical_model_validated':False}
    return check

class Checks:
    def __init__(self,p):self.p=p;self.errors=[];self.count=0;self.predictions=0;self.maximum_prediction_difference=D(0)
    def require(self,ok,label):
        self.count+=1
        if not ok:self.errors.append(label)
    def near(self,a,b,tol,label):self.require(abs(D(a)-D(b))<=D(tol),label)
    def score(self,recorded,records,coefficients,tau,label):
        ref=reference.score(records,coefficients,tau);self.require(len(recorded['rows'])==len(records),label+': all records')
        for item,r,expected in zip(recorded['rows'],records,ref['rows']):
            self.require((item['cell_id'],item['operation_index'],item['discharge_index'])==(r['cell_id'],r['operation_index'],r['discharge_index']),label+': source record identity')
            self.require(item['scored_samples']==len(r['t'])-1,label+': initial anchor excluded')
            predictions=model.predict(r,coefficients,None if tau is None else float(tau));fingerprint=hashlib.sha256(('\n'.join(format(v,'.17g') for v in predictions)+'\n').encode()).hexdigest();self.require(item['prediction_sha256']==fingerprint,label+': exact prediction readback')
            for a,b in zip(predictions,expected['predictions']):
                diff=abs(D.from_float(a)-b);self.maximum_prediction_difference=max(self.maximum_prediction_difference,diff);self.predictions+=1;self.require(diff<=D(self.p['audit_tolerances']['prediction_V']),label+': independent nodal voltage')
            for key in ['MSE_V2','RMSE_V','maximum_absolute_error_V','mean_error_V','source_sample_linear_energy_Wh','predicted_sample_linear_energy_Wh','terminal_energy_relative_error']:
                tol=self.p['audit_tolerances']['MSE_V2'] if key=='MSE_V2' else self.p['audit_tolerances']['energy_Wh'] if key.endswith('_Wh') else self.p['audit_tolerances']['prediction_V'];self.near(item[key],expected[key],tol,label+': independent '+key)
        for key in ['macro_MSE_V2','macro_RMSE_V','maximum_absolute_error_V','maximum_absolute_terminal_energy_relative_error']:self.near(recorded[key],ref[key],self.p['audit_tolerances']['MSE_V2'] if key=='macro_MSE_V2' else self.p['audit_tolerances']['prediction_V'],label+': aggregate '+key)
        return ref
    def result(self):return {'status':'PASS' if not self.errors else 'FAIL','checks':self.count,'independent_nodal_prediction_comparisons':self.predictions,'maximum_independent_nodal_prediction_difference_V':str(self.maximum_prediction_difference),'errors':self.errors,'physical_model_validated':False,'physical_parameters_identified':False,'independent_full_MAT_reader_used':False}

@guarded
def check_fit(report,p):
    c=Checks(p);access=[];traincells=[data.load_cell(k,p['training_cells'],access) for k in p['training_cells']];selectcells=[data.load_cell(k,p['selection_cells'],access) for k in p['selection_cells']];train=[r for cell in traincells for r in cell['records']];selection=[r for cell in selectcells for r in cell['records']]
    c.require(report['training_source']==[data.metadata(v) for v in traincells] and report['selection_source']==[data.metadata(v) for v in selectcells],'complete training/selection metadata')
    c.require(report['source_access']==access and report['evaluation_cells_decoded']==[],'evaluation cells unopened during fit')
    for key in ['future_voltage_or_Capacity_used_as_features','physical_parameters_identified','physical_model_validated']:c.require(report[key] is False,'unpromoted '+key)
    c.require(report['limits']==p['limits'],'all fit limits')
    c.require([v['model_id'] for v in report['candidates']]==['oneRC-tau-'+v for v in p['tau_grid_s']],'complete ordered tau grid')
    controls=[]
    for name,item,tau in [('rint',report['baseline'],None)]+[(v['model_id'],v,v['fit']['tau_s']) for v in report['candidates']]:
        fitted=item['fit'];beta=fitted['chosen']['coefficients'];expected=reference.solve(train,tau)
        c.require(len(beta)==(3 if tau is None else 4) and all(D(v)>=0 for v in beta[2:]),name+': passive parameter shape')
        c.require(fitted['tau_s']==tau and fitted['training_records']==len(train) and fitted['training_samples']==sum(len(r['t'])-1 for r in train),name+': fitting source coverage')
        for a,b in zip(beta,expected['coefficients']):c.near(a,b,p['audit_tolerances']['coefficient_absolute'],name+': independent normal-equation coefficient')
        c.near(fitted['chosen']['macro_training_MSE_V2'],expected['macro_training_MSE_V2'],p['audit_tolerances']['MSE_V2'],name+': independent optimal passive loss')
        scored=c.score(item['selection_score'],selection,beta,tau,name+'/selection');controls.append({'model_id':name,'independent_training_MSE_V2':expected['macro_training_MSE_V2'],'independent_selection_MSE_V2':str(scored['macro_MSE_V2']),'independent_active_mask':expected['mask']})
    minimum=min(D(x['independent_selection_MSE_V2']) for x in controls[1:]);chosen=next(v for v in controls[1:] if D(v['independent_selection_MSE_V2'])<=minimum+D(p['selection_tie_absolute_MSE_V2']));c.require(chosen['model_id']==report['selected_candidate_id'],'independent frozen selection')
    c.require(report['selected_tau_s']==next(v['fit']['tau_s'] for v in report['candidates'] if v['model_id']==report['selected_candidate_id']),'selected tau identity')
    return {**c.result(),'controls':controls,'evaluation_cells_decoded':[],'source_access':access,'independent_fit_method':'Decimal80 pivoted normal equations with passive active-set enumeration;primary uses normalized two-pass QR. No evaluation data decoded.'}

@guarded
def check_evaluation(report,fitted,p):
    c=Checks(p);access=[];chosen=next(v for v in fitted['candidates'] if v['model_id']==fitted['selected_candidate_id']);models={'rint':fitted['baseline']['fit'],'oneRC':chosen['fit']}
    c.require(report['selected_candidate_id']==chosen['model_id'] and report['selected_tau_s']==chosen['fit']['tau_s'],'same frozen selected model')
    for key in ['parameters_reselected_or_refitted_on_evaluation','untouched_global_confirmatory_holdout','physical_model_validated','thermal_or_lifetime_model_validated','redistribution_license_established']:c.require(report[key] is False,'unpromoted '+key)
    c.require(report['evaluation_decoding_after_external_fit_and_audit_hash_checks'] and report['conditional_on_measured_current_and_initial_voltage'] and report['operating_authority']=='none','evaluation contract')
    c.require(report['limits']==p['limits'] and [v['cell_id'] for v in report['cases']]==p['evaluation_cells'],'complete evaluation cells and limits')
    groups=defaultdict(list)
    for cell in fitted['training_source']+fitted['selection_source']:
        for r in cell['records']:groups[r['voltage_time_sha256']].append({'cell_id':cell['cell_id'],'operation_index':r['operation_index']})
    for case in report['cases']:
        cell=case['cell_id'];source=data.load_cell(cell,p['evaluation_cells'],access);c.require('retained_failure' not in case,cell+': complete evaluation')
        c.require(case['source']==data.metadata(source),cell+': full original source coverage')
        for r in source['records']:groups[r['voltage_time_sha256']].append({'cell_id':cell,'operation_index':r['operation_index']})
        for name,m in models.items():
            c.score(case['scores'][name],source['records'],m['chosen']['coefficients'],m['tau_s'],cell+'/'+name)
            score=case['scores'][name];expected={'macro_voltage_RMSE_pass':D(score['macro_RMSE_V'])<=D(p['diagnostics']['macro_RMSE_V']),'maximum_voltage_error_pass':D(score['maximum_absolute_error_V'])<=D(p['diagnostics']['maximum_absolute_voltage_error_V']),'maximum_energy_error_pass':D(score['maximum_absolute_terminal_energy_relative_error'])<=D(p['diagnostics']['maximum_absolute_per_record_terminal_energy_relative_error'])};c.require(case['absolute_diagnostics'][name]==expected,cell+': separate absolute diagnostics')
        base=D(case['scores']['rint']['macro_RMSE_V']);new=D(case['scores']['oneRC']['macro_RMSE_V']);gain=1-new/base if base>0 else None
        c.require((gain is None)==(case['relative_macro_RMSE_reduction'] is None),cell+': defined paired contrast')
        if gain is not None:c.near(case['relative_macro_RMSE_reduction'],gain,p['audit_tolerances']['prediction_V'],cell+': relative contrast')
        c.require(case['relative_improvement_diagnostic_met']==(case['relative_macro_RMSE_reduction'] is not None and D(case['relative_macro_RMSE_reduction'])>=D(p['diagnostics']['relative_voltage_improvement_required_each_evaluation_cell'])),cell+': relative threshold')
    duplicate=[{'sha256':h,'records':items} for h,items in sorted(groups.items()) if len({v['cell_id'] for v in items})>1];c.require(report['cross_cell_duplicate_groups']==duplicate and report['source_access']==access,'heldout source/duplicate readback')
    admitted=not duplicate;c.require(report['local_evaluation_admitted']==admitted,'local admission does not imply global independence')
    status='INDETERMINATE' if not admitted or any(v['relative_macro_RMSE_reduction'] is None for v in report['cases']) else 'MET' if all(v['relative_improvement_diagnostic_met'] for v in report['cases']) else 'NOT_MET';c.require(report['relative_improvement_hypothesis']==status,'retained relative-improvement finding')
    return {**c.result(),'source_access':access,'relative_improvement_hypothesis':status,'evaluation_cells_decoded':p['evaluation_cells'],'model_reselected_or_refitted':False,'independent_metrics_method':'Decimal80 state propagation and Simpson products;complete frozen-model conditional voltage paths compared without fitting evaluation cells.'}
