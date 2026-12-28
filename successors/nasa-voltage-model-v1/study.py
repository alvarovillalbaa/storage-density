"""Fit/selection seal precedes locally withheld cell decoding and evaluation."""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import data
import fit
import model

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/nasa-voltage-model/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','source-audit.json','design.json','development.json','deviation.json','data.py','model.py','fit.py','reference.py','study.py','audit.py','tests/unit/test_voltage.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(raw):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
def encoded(d):return (json.dumps(d,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,d):
    path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(d)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    for name,meta in load((HERE/'source-contract.json').read_bytes())['files'].items():
        rel=Path(name);p=(OWNER/rel).resolve()
        if rel.is_absolute() or '..' in rel.parts or not p.is_relative_to(OWNER):raise ValueError('unconfined source')
        raw=p.read_bytes()
        if sha(raw)!=meta['sha256'] or len(raw)!=meta['bytes']:raise ValueError('source drift:'+name)
    p=load((HERE/'protocol.json').read_bytes());validate_partitions(p);design=load((HERE/'design.json').read_bytes())
    for key in ['training_cells','selection_cells','evaluation_cells','tau_grid_s','trend_degree','diagnostics']:
        if p[key]!=design[key]:raise ValueError('early design changed:'+key)
    return p
def validate_partitions(p):
    groups=[p[k] for k in ['training_cells','selection_cells','evaluation_cells']];names=[v for group in groups for v in group]
    if any(not group for group in groups) or len(names)!=len(set(names)) or set(names)!={'B0025','B0026','B0027','B0028'}:raise ValueError('complete disjoint whole-cell roles required')
    tau=list(map(float,p['tau_grid_s']))
    if any(v<=0 for v in tau) or len(tau)!=len(set(tau)):raise ValueError('distinct positive RC constants required')
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    frozen=load(raw)
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for name,h in frozen['files'].items():
        if sha((HERE/name).read_bytes())!=h:raise ValueError('frozen local drift:'+name)
    return sources()
def envelope(digest):return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes())}
def fitting(digest):
    p=checked(digest);access=[];training=[data.load_cell(c,p['training_cells'],access) for c in p['training_cells']];selection=[data.load_cell(c,p['selection_cells'],access) for c in p['selection_cells']];train=[r for c in training for r in c['records']];select=[r for c in selection for r in c['records']]
    def run(tau):
        fitted=fit.solve(train,tau);return {'fit':fitted,'selection_score':model.score(select,fitted['chosen']['coefficients'],tau)}
    baseline=run(None);candidates=[{'model_id':'oneRC-tau-'+str(tau),**run(float(tau))} for tau in p['tau_grid_s']];minimum=min(float(v['selection_score']['macro_MSE_V2']) for v in candidates);chosen=next(v for v in candidates if float(v['selection_score']['macro_MSE_V2'])<=minimum+float(p['selection_tie_absolute_MSE_V2']))
    checked(digest)
    return {**envelope(digest),'status':'FITTED_EXPLORATORY','training_source':[data.metadata(c) for c in training],'selection_source':[data.metadata(c) for c in selection],'source_access':access,'baseline':baseline,'candidates':candidates,'selected_candidate_id':chosen['model_id'],'selected_tau_s':chosen['fit']['tau_s'],'evaluation_cells_decoded':[],'future_voltage_or_Capacity_used_as_features':False,'physical_parameters_identified':False,'physical_model_validated':False,'limits':p['limits']}
def report_bound(name,digest,expected):
    raw=(HERE/'results'/name).read_bytes()
    if sha(raw)!=expected:raise ValueError('external '+name+' differs')
    result=load(raw)
    if result['version']!=VERSION or result['freeze_sha256']!=digest:raise ValueError('report source binding differs')
    return result
def fit_audit(digest,fit_sha):
    import audit
    p=checked(digest);fitted=report_bound('fit.json',digest,fit_sha);out=audit.check_fit(fitted,p);checked(digest);return {**envelope(digest),'fit_sha256':fit_sha,**out}
def accepted_fit(digest,fit_sha,audit_sha):
    p=checked(digest);fitted=report_bound('fit.json',digest,fit_sha);accepted=report_bound('fit-audit.json',digest,audit_sha)
    if accepted['status']!='PASS' or accepted['fit_sha256']!=fit_sha or accepted['evaluation_cells_decoded']!=[]:raise ValueError('fit is not independently accepted before evaluation')
    return p,fitted
def evaluate(digest,fit_sha,audit_sha):
    p,fitted=accepted_fit(digest,fit_sha,audit_sha);chosen=next(v for v in fitted['candidates'] if v['model_id']==fitted['selected_candidate_id']);models={'rint':fitted['baseline']['fit'],'oneRC':chosen['fit']};access=[];cases=[];groups=defaultdict(list)
    for c in fitted['training_source']+fitted['selection_source']:
        for r in c['records']:groups[r['voltage_time_sha256']].append({'cell_id':c['cell_id'],'operation_index':r['operation_index']})
    for cell in p['evaluation_cells']:
        try:
            source=data.load_cell(cell,p['evaluation_cells'],access);scores={name:model.score(source['records'],m['chosen']['coefficients'],None if m['tau_s'] is None else float(m['tau_s'])) for name,m in models.items()}
            for r in source['records']:groups[r['voltage_time_sha256']].append({'cell_id':cell,'operation_index':r['operation_index']})
            base=float(scores['rint']['macro_RMSE_V']);new=float(scores['oneRC']['macro_RMSE_V']);gain=None if base<=0 else 1-new/base;diagnostics={}
            for name,score in scores.items():diagnostics[name]={'macro_voltage_RMSE_pass':float(score['macro_RMSE_V'])<=float(p['diagnostics']['macro_RMSE_V']),'maximum_voltage_error_pass':float(score['maximum_absolute_error_V'])<=float(p['diagnostics']['maximum_absolute_voltage_error_V']),'maximum_energy_error_pass':float(score['maximum_absolute_terminal_energy_relative_error'])<=float(p['diagnostics']['maximum_absolute_per_record_terminal_energy_relative_error'])}
            cases.append({'cell_id':cell,'source':data.metadata(source),'scores':scores,'relative_macro_RMSE_reduction':None if gain is None else format(gain,'.17g'),'relative_improvement_diagnostic_met':gain is not None and gain>=float(p['diagnostics']['relative_voltage_improvement_required_each_evaluation_cell']),'absolute_diagnostics':diagnostics})
        except Exception as exc:cases.append({'cell_id':cell,'retained_failure':type(exc).__name__+':'+str(exc)})
    duplicates=[{'sha256':h,'records':items} for h,items in sorted(groups.items()) if len({v['cell_id'] for v in items})>1];complete=all('retained_failure' not in c for c in cases);admitted=complete and not duplicates
    status='INDETERMINATE' if not admitted or any(c.get('relative_macro_RMSE_reduction') is None for c in cases) else 'MET' if all(c['relative_improvement_diagnostic_met'] for c in cases) else 'NOT_MET'
    checked(digest)
    return {**envelope(digest),'fit_sha256':fit_sha,'fit_audit_sha256':audit_sha,'selected_candidate_id':chosen['model_id'],'selected_tau_s':chosen['fit']['tau_s'],'source_access':access,'cases':cases,'cross_cell_duplicate_groups':duplicates,'local_evaluation_admitted':admitted,'relative_improvement_hypothesis':status,'parameters_reselected_or_refitted_on_evaluation':False,'evaluation_decoding_after_external_fit_and_audit_hash_checks':True,'untouched_global_confirmatory_holdout':False,'conditional_on_measured_current_and_initial_voltage':True,'physical_model_validated':False,'thermal_or_lifetime_model_validated':False,'redistribution_license_established':False,'operating_authority':'none','limits':p['limits']}
def evaluation_audit(digest,fit_sha,fit_audit_sha,evaluation_sha):
    import audit
    p,fitted=accepted_fit(digest,fit_sha,fit_audit_sha);report=report_bound('evaluation.json',digest,evaluation_sha)
    if report['fit_sha256']!=fit_sha or report['fit_audit_sha256']!=fit_audit_sha:raise ValueError('evaluation fitted-parameter binding differs')
    out=audit.check_evaluation(report,fitted,p);checked(digest);return {**envelope(digest),'fit_sha256':fit_sha,'fit_audit_sha256':fit_audit_sha,'evaluation_sha256':evaluation_sha,**out}
def main():
    parser=argparse.ArgumentParser();actions=['fit','fit-audit','evaluate','evaluation-audit'];parser.add_argument('action',choices=['seal',*actions,*[a+'-replay' for a in actions]])
    for key in ['freeze','fit','fit-audit','evaluation','evaluation-audit']:parser.add_argument('--'+key+'-sha256')
    a=parser.parse_args();digest=a.freeze_sha256
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha((HERE/n).read_bytes()) for n in FILES}}));return 0
    p=checked(digest);action=a.action.removesuffix('-replay');replay=a.action.endswith('-replay');filename={'fit':'fit.json','fit-audit':'fit-audit.json','evaluate':'evaluation.json','evaluation-audit':'evaluation-audit.json'}[action]
    if action in ('evaluate','evaluation-audit'):accepted_fit(digest,a.fit_sha256,a.fit_audit_sha256)
    if not replay:exclusive(HERE/'results'/('first-'+action+'-attempt.json'),{'action':action,'freeze_sha256':digest,'fit_sha256':a.fit_sha256,'fit_audit_sha256':a.fit_audit_sha256,'evaluation_sha256':a.evaluation_sha256})
    result=fitting(digest) if action=='fit' else fit_audit(digest,a.fit_sha256) if action=='fit-audit' else evaluate(digest,a.fit_sha256,a.fit_audit_sha256) if action=='evaluate' else evaluation_audit(digest,a.fit_sha256,a.fit_audit_sha256,a.evaluation_sha256)
    if replay:
        expected={'fit':a.fit_sha256,'fit-audit':a.fit_audit_sha256,'evaluate':a.evaluation_sha256,'evaluation-audit':a.evaluation_audit_sha256}[action];raw=(HERE/'results'/filename).read_bytes()
        if sha(raw)!=expected or raw!=encoded(result):raise ValueError('exact '+action+' replay differs')
        print('PASS exact '+action+' '+sha(raw))
    else:print(exclusive(HERE/'results'/filename,result))
    if len(encoded(result))>p['maximum_report_bytes']:raise ValueError('report budget exceeded;first output retained')
    return int('audit' in action and result['status']!='PASS')
if __name__=='__main__':raise SystemExit(main())
