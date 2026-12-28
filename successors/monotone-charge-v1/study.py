"""Exclusive exploratory fit, numerical audits and full exposed-cell scoring."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import model
import fit

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];PARENT=HERE.parent/'nasa-voltage-model-v1';VERSION='en02/monotone-charge/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','deviation.json','model.py','fit.py','reference.py','study.py','audit.py','tests/unit/test_monotone.py')
spec=importlib.util.spec_from_file_location('monotone_frozen_data',PARENT/'data.py');data=importlib.util.module_from_spec(spec);spec.loader.exec_module(data)


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):
    def pairs(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as f:f.write(encoded(value))
    return sha(path)


def sources():
    contract=load(HERE/'source-contract.json')
    required={'successors/nasa-discharge-intake-v1.0.1/source/selected-package.zip','successors/nasa-voltage-model-v1/model.py',
              'successors/nasa-voltage-model-v1/data.py','successors/nasa-voltage-model-v1/results/fit.json',
              'successors/nasa-voltage-model-v1/results/fit-audit.json','successors/nasa-voltage-model-v1/results/evaluation.json'}
    if not required<=set(contract['files']):raise ValueError('mandatory producer closure absent')
    for name,meta in contract['files'].items():
        path=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not path.is_relative_to(OWNER):raise ValueError('unconfined source')
        if sha(path)!=meta['sha256'] or path.stat().st_size!=meta['bytes']:raise ValueError('source drift:'+name)
    p=load(HERE/'protocol.json')
    if p['version']!=VERSION or p['training_cells']!=['B0025'] or p['scoring_cells']!=['B0025','B0026','B0027','B0028'] or p['tau_s']!=100 or p['knots_Ah']!=list(model.KNOTS):raise ValueError('registered design differs')
    if p['expected_scored_record_arms']!=448 or p['new_arms']!=['monotone_rint','monotone_rc'] or p['baseline_arms']!=['quadratic_rint','quadratic_rc']:raise ValueError('registered arms differ')
    if load(PARENT/'results/fit-audit.json')['status']!='PASS' or load(PARENT/'results/fit.json')['selected_tau_s']!='100':raise ValueError('parent coefficient seal differs')
    return p


def checked(digest):
    if sha(HERE/'freeze.json')!=digest:raise ValueError('external freeze differs')
    frozen=load(HERE/'freeze.json')
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for name,h in frozen['files'].items():
        if sha(HERE/name)!=h:raise ValueError('frozen source changed:'+name)
    return sources()
def header(digest):return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha(HERE/'source-contract.json')}
def bound(name,digest,expected):
    path=HERE/'results'/name
    if sha(path)!=expected:raise ValueError('external report differs:'+name)
    value=load(path)
    if value['version']!=VERSION or value['freeze_sha256']!=digest:raise ValueError('report freeze differs')
    return value
def cell(name,allowed,access,p):
    source=data.load_cell(name,allowed,access)
    if len(source['records'])!=p['discharges_per_cell'] or sum(len(r['t']) for r in source['records'])!=p['samples_per_cell']:raise ValueError('complete source record/sample counts differ')
    return source


def fitting(digest):
    p=checked(digest);access=[];source=cell('B0025',p['training_cells'],access,p)
    models={name:fit.solve(source['records'],None if name=='monotone_rint' else p['tau_s']) for name in p['new_arms']}
    checked(digest)
    return {**header(digest),'status':'FITTED_EXPLORATORY','source_access':access,'training_source':data.metadata(source),'models':models,
            'new_selection_performed':False,'future_voltage_or_Capacity_used_as_features':False,'physical_parameters_identified':False}
def fit_audit(digest,fit_sha):
    import audit
    p=checked(digest);fitted=bound('fit.json',digest,fit_sha);result=audit.check_fit(fitted,p);checked(digest)
    return {**header(digest),'fit_sha256':fit_sha,**result}
def accepted(digest,fit_sha,audit_sha):
    p=checked(digest);fitted=bound('fit.json',digest,fit_sha);audited=bound('fit-audit.json',digest,audit_sha)
    if fitted['status']!='FITTED_EXPLORATORY' or audited['status']!='PASS' or audited['fit_sha256']!=fit_sha:raise ValueError('fit not independently accepted')
    return p,fitted
def modelspecs(fitted):
    old=load(PARENT/'results/fit.json');chosen=next(v for v in old['candidates'] if v['model_id']==old['selected_candidate_id'])
    return {'monotone_rint':(fitted['models']['monotone_rint']['chosen']['coefficients'],None,'new'),
            'monotone_rc':(fitted['models']['monotone_rc']['chosen']['coefficients'],100,'new'),
            'quadratic_rint':(old['baseline']['fit']['chosen']['coefficients'],None,'old'),
            'quadratic_rc':(chosen['fit']['chosen']['coefficients'],100,'old')}
def derived(scores,p):
    relative={new:format(1-float(scores[new]['macro_RMSE_V'])/float(scores[old]['macro_RMSE_V']),'.17g') for new,old in [('monotone_rint','quadratic_rint'),('monotone_rc','quadratic_rc')]}
    absolute={name:{'macro_RMSE_pass':float(s['macro_RMSE_V'])<=float(p['diagnostics']['macro_RMSE_V']),
                    'maximum_voltage_error_pass':float(s['maximum_absolute_error_V'])<=float(p['diagnostics']['maximum_absolute_voltage_error_V']),
                    'maximum_energy_error_pass':float(s['maximum_absolute_terminal_energy_relative_error'])<=float(p['diagnostics']['maximum_absolute_per_record_terminal_energy_relative_error'])} for name,s in scores.items()}
    return {'relative_macro_RMSE_reduction_vs_matching_quadratic':relative,'absolute_diagnostics':absolute,
            'relative_monotone_RC_RMSE_reduction_vs_monotone_Rint':format(1-float(scores['monotone_rc']['macro_RMSE_V'])/float(scores['monotone_rint']['macro_RMSE_V']),'.17g')}


def evaluate(digest,fit_sha,audit_sha):
    p,fitted=accepted(digest,fit_sha,audit_sha);specs=modelspecs(fitted);access=[];cases=[]
    for name in p['scoring_cells']:
        try:
            source=cell(name,p['scoring_cells'],access,p);scores={}
            for arm,(beta,tau,kind) in specs.items():
                scores[arm]=model.score(source['records'],beta,tau,fitted['models'][arm]['training_charge_domain_Ah']) if kind=='new' else model.legacy.score(source['records'],beta,tau)
            cases.append({'cell_id':name,'source':data.metadata(source),'scores':scores,**derived(scores,p)})
        except Exception as exc:cases.append({'cell_id':name,'retained_failure':type(exc).__name__+':'+str(exc)})
        print(json.dumps({'cell_scored':name,'cases_retained':len(cases)}),flush=True)
    complete=len(cases)==4 and all('retained_failure' not in c for c in cases)
    target=[c for c in cases if c['cell_id'] in p['relative_target_comparison_cells']]
    outcome='INDETERMINATE' if not complete else 'MET' if all(float(c['relative_macro_RMSE_reduction_vs_matching_quadratic']['monotone_rc'])>=float(p['diagnostics']['relative_RMSE_reduction_required_each_comparison_cell']) for c in target) else 'NOT_MET'
    checked(digest)
    return {**header(digest),'status':'PASS' if complete else 'FAIL','fit_sha256':fit_sha,'fit_audit_sha256':audit_sha,'source_access':access,'cases':cases,
            'record_arm_count':sum(sum(len(s['rows']) for s in c['scores'].values()) for c in cases if 'scores' in c),'exploratory_relative_improvement_target':outcome,
            'model_selection_or_evaluation_refit_performed':False,'independent_confirmatory_holdout':False,'new_measurements':0,'physical_parameters_identified':False,
            'physical_model_validated':False,'thermal_or_lifetime_validated':False,'operating_authority':'none'}
def evaluation_audit(digest,fit_sha,audit_sha,evaluation_sha):
    import audit
    p,fitted=accepted(digest,fit_sha,audit_sha);evaluation=bound('evaluation.json',digest,evaluation_sha)
    if evaluation['fit_sha256']!=fit_sha or evaluation['fit_audit_sha256']!=audit_sha:raise ValueError('evaluation fit binding differs')
    result=audit.check_evaluation(evaluation,fitted,p);checked(digest)
    return {**header(digest),'fit_sha256':fit_sha,'fit_audit_sha256':audit_sha,'evaluation_sha256':evaluation_sha,**result}


def main():
    actions=['fit','fit-audit','evaluate','evaluation-audit'];parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['seal',*actions,*[x+'-replay' for x in actions]])
    for key in ['freeze','fit','fit-audit','evaluation','evaluation-audit']:parser.add_argument('--'+key+'-sha256')
    args=parser.parse_args();digest=args.freeze_sha256
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    checked(digest);action=args.action.removesuffix('-replay');replay=args.action.endswith('-replay')
    filename={'fit':'fit.json','fit-audit':'fit-audit.json','evaluate':'evaluation.json','evaluation-audit':'evaluation-audit.json'}[action]
    if not replay:exclusive(HERE/'results'/('first-'+action+'-attempt.json'),{'action':action,'freeze_sha256':digest,'fit_sha256':args.fit_sha256,'fit_audit_sha256':args.fit_audit_sha256,'evaluation_sha256':args.evaluation_sha256})
    result=fitting(digest) if action=='fit' else fit_audit(digest,args.fit_sha256) if action=='fit-audit' else evaluate(digest,args.fit_sha256,args.fit_audit_sha256) if action=='evaluate' else evaluation_audit(digest,args.fit_sha256,args.fit_audit_sha256,args.evaluation_sha256)
    if replay:
        expected={'fit':args.fit_sha256,'fit-audit':args.fit_audit_sha256,'evaluate':args.evaluation_sha256,'evaluation-audit':args.evaluation_audit_sha256}[action]
        if sha(HERE/'results'/filename)!=expected or (HERE/'results'/filename).read_bytes()!=encoded(result):raise ValueError('exact replay differs:'+action)
    else:exclusive(HERE/'results'/filename,result)
    print(json.dumps({'action':action,'status':result['status'],'sha256':sha(HERE/'results'/filename)}),flush=True)
    if result['status']=='FAIL':raise SystemExit(1)


if __name__=='__main__':main()
