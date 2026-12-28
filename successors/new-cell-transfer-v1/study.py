"""Pre-acquisition registration and gated,offline four-model cell comparison."""

import argparse
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import zipfile
import zlib
import intake
import acquire

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/new-cell-transfer/1.0.0'
FILES=('README.md','protocol.json','models.json','prior-histories.json','source-contract.json','deviation.json','acquire.py','intake.py','study.py','tests/unit/test_transfer.py','development.json')


def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);value=importlib.util.module_from_spec(spec);sys.modules[name]=value;spec.loader.exec_module(value);return value
mono=module('transfer_monotone',HERE.parent/'monotone-charge-v1/model.py')
mono_ref=module('transfer_monotone_ref',HERE.parent/'monotone-charge-v1/reference.py')
quad_ref=module('transfer_quadratic_ref',HERE.parent/'nasa-voltage-model-v1/reference.py')
mat5=module('transfer_frozen_mat5',HERE.parent/'nasa-discharge-intake-v1.0.1/mat5.py')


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
    with path.open('xb') as stream:stream.write(encoded(value))
    return sha(path)
def header(registration):return {'version':VERSION,'registration_sha256':registration,'models_sha256':sha(HERE/'models.json')}


def sources():
    contract=load(HERE/'source-contract.json')
    for name,meta in contract['files'].items():
        path=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not path.is_relative_to(OWNER):raise ValueError('unconfined source')
        if sha(path)!=meta['sha256'] or path.stat().st_size!=meta['bytes']:raise ValueError('producer drift:'+name)
    p=load(HERE/'protocol.json');models=load(HERE/'models.json')
    if p['version']!=VERSION or p['cells']!=['B0045','B0046','B0047','B0048'] or set(models['models'])!=set(p['models']):raise ValueError('registered cells/models differ')
    for name,h in models['producer_fit_sha256'].items():
        if sha(OWNER/name)!=h:raise ValueError('frozen producer fit differs')
    fitted=load(HERE.parent/'monotone-charge-v1/results/fit.json');old=load(HERE.parent/'nasa-voltage-model-v1/results/fit.json')
    selected=next(v for v in old['candidates'] if v['model_id']==old['selected_candidate_id'])
    expected={'monotone_rint':fitted['models']['monotone_rint']['chosen']['coefficients'],'monotone_rc':fitted['models']['monotone_rc']['chosen']['coefficients'],
              'quadratic_rint':old['baseline']['fit']['chosen']['coefficients'],'quadratic_rc':selected['fit']['chosen']['coefficients']}
    if any(models['models'][arm]['coefficients']!=beta for arm,beta in expected.items()):raise ValueError('coefficient packet differs from producer')
    for arm,m in models['models'].items():
        if m['tau_s']!=(100 if arm.endswith('_rc') else None):raise ValueError('RC constant differs from producer')
    previous=load(HERE.parent/'monotone-charge-v1/results/evaluation.json')
    expected_records=[{'cell_id':case['cell_id'],'operation_index':r['operation_index'],'voltage_time_sha256':r['voltage_time_sha256']} for case in previous['cases'] for r in case['source']['records']]
    prior=load(HERE/'prior-histories.json')
    if prior['records']!=expected_records or prior['producer_evaluation_sha256']!=sha(HERE.parent/'monotone-charge-v1/results/evaluation.json'):raise ValueError('prior exposure packet differs')
    return p
def checked(registration):
    if sha(HERE/'registration.json')!=registration:raise ValueError('external registration differs')
    frozen=load(HERE/'registration.json')
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('registration closure differs')
    for name,h in frozen['files'].items():
        if sha(HERE/name)!=h:raise ValueError('registered source changed:'+name)
    return sources()


def validate_admission(admission,p,raw,readme,registration):
    if admission['registration_sha256']!=registration or admission['status']!='SOURCE_BYTES_ADMITTED_NOT_SCIENTIFICALLY_DECODED' or admission['numeric_values_decoded'] is not False:raise ValueError('unaccepted source admission')
    if len(raw)!=p['selected_uncompressed_bytes'] or format(zlib.crc32(raw)&0xffffffff,'08x')!=p['selected_CRC32']:raise ValueError('registered source size/CRC differs')
    members,documentation=acquire.inspect_package(raw,p['cells'],p['maximum_MAT_member_bytes'])
    if members!=admission['members'] or documentation!=readme:raise ValueError('source member/documentation identity differs')
    return members
def source_gate(registration,source_sha):
    p=checked(registration);path=HERE/'source-admission.json'
    if not path.is_file():raise ValueError('source admission missing;no new cell decoded')
    if sha(path)!=source_sha:raise ValueError('external source admission differs')
    admission=load(path);expected={'source/selected-package.zip','source/SOURCE-README.txt'}
    if set(admission['files'])!=expected:raise ValueError('source file closure differs')
    for name,meta in admission['files'].items():
        path=HERE/name
        if sha(path)!=meta['sha256'] or path.stat().st_size!=meta['bytes']:raise ValueError('source bytes changed')
    raw=(HERE/'source/selected-package.zip').read_bytes();readme=(HERE/'source/SOURCE-README.txt').read_bytes()
    validate_admission(admission,p,raw,readme,registration);return p,admission
def read_cell(cell,p,admission):
    if cell not in p['cells']:raise ValueError('unregistered cell')
    member=admission['members'][cell]
    with zipfile.ZipFile(HERE/'source/selected-package.zip') as archive:
        info=archive.getinfo(member['member'])
        if info.file_size>p['maximum_MAT_member_bytes']:raise ValueError('MAT member budget differs')
        raw=archive.read(info)
    result=intake.records_from_tree(mat5.read(raw),cell,p);result['MAT_member_sha256']=hashlib.sha256(raw).hexdigest();return result


def decisions(scores,p):
    limits=p['diagnostics'];baseline=float(scores['quadratic_rc']['macro_RMSE_V']);ratio=None if baseline<=0 else format(1-float(scores['monotone_rc']['macro_RMSE_V'])/baseline,'.17g')
    return {'relative_RC_RMSE_reduction':ratio,'absolute_diagnostics':{name:{'macro_RMSE_pass':float(s['macro_RMSE_V'])<=float(limits['macro_RMSE_V']),
            'maximum_voltage_error_pass':float(s['maximum_absolute_error_V'])<=float(limits['maximum_absolute_voltage_error_V']),
            'maximum_energy_error_pass':float(s['maximum_absolute_terminal_energy_relative_error'])<=float(limits['maximum_absolute_terminal_energy_relative_error'])} for name,s in scores.items()}}


def duplicate_groups(observed,prior):
    groups={}
    for row in prior+observed:groups.setdefault(row['voltage_time_sha256'],[]).append(row)
    new_ids={(r['cell_id'],r['operation_index']) for r in observed}
    return [{'voltage_time_sha256':h,'records':rows} for h,rows in sorted(groups.items())
            if len(rows)>1 and any((r['cell_id'],r['operation_index']) in new_ids for r in rows)]


def evaluate(registration,source_sha):
    p,admission=source_gate(registration,source_sha);models=load(HERE/'models.json')['models'];cases=[];observed=[]
    for cell in p['cells']:
        case={'cell_id':cell}
        try:
            source=read_cell(cell,p,admission);case['source']=intake.metadata(source);intake.require_complete(source);scores={}
            observed.extend({'cell_id':cell,'operation_index':r['operation_index'],'voltage_time_sha256':r['voltage_time_sha256']} for r in source['records'])
            for arm,m in models.items():scores[arm]=mono.score(source['records'],m['coefficients'],m['tau_s'],m['training_charge_domain_Ah']) if arm.startswith('monotone') else mono.legacy.score(source['records'],m['coefficients'],m['tau_s'])
            case.update(status='PASS',scores=scores,**decisions(scores,p))
        except Exception as exc:case.update(status='FAIL',retained_failure=type(exc).__name__+':'+str(exc))
        cases.append(case)
    duplicates=duplicate_groups(observed,load(HERE/'prior-histories.json')['records']);complete=all(c['status']=='PASS' for c in cases) and not duplicates
    target='INDETERMINATE' if not complete or any(c.get('relative_RC_RMSE_reduction') is None for c in cases) else 'MET' if all(float(c['relative_RC_RMSE_reduction'])>=float(p['diagnostics']['relative_RMSE_reduction_each_cell']) for c in cases) else 'NOT_MET'
    return {**header(registration),'source_admission_sha256':source_sha,'status':'PASS' if complete else 'FAIL','cases':cases,'relative_transfer_target':target,
            'cross_history_duplicate_groups':duplicates,'local_new_cell_admitted':complete,'new_fit_or_selection':False,'physical_parameters_identified':False,'physical_pack_thermal_lifetime_validated':False,'global_prior_exposure_known':False,'operating_authority':'none'}


def audit(registration,source_sha,study_sha):
    from decimal import Decimal as D,localcontext
    p,admission=source_gate(registration,source_sha);path=HERE/'results/study.json'
    if sha(path)!=study_sha:raise ValueError('external study differs')
    report=load(path)
    if report['status']!='PASS' or report['registration_sha256']!=registration or report['source_admission_sha256']!=source_sha or [c['cell_id'] for c in report['cases']]!=p['cells']:raise ValueError('unaccepted complete study')
    models=load(HERE/'models.json')['models'];checks=predictions=records=0;observed=[]
    with localcontext() as ctx:
        ctx.prec=80
        for case in report['cases']:
            source=read_cell(case['cell_id'],p,admission);intake.require_complete(source)
            observed.extend({'cell_id':case['cell_id'],'operation_index':r['operation_index'],'voltage_time_sha256':r['voltage_time_sha256']} for r in source['records'])
            if case['source']!=intake.metadata(source) or set(case['scores'])!=set(models):raise ValueError('source/arm completeness differs')
            for arm,m in models.items():
                expected=mono_ref.score(source['records'],m['coefficients'],m['tau_s'],m['training_charge_domain_Ah']) if arm.startswith('monotone') else quad_ref.score(source['records'],m['coefficients'],m['tau_s']);actual=case['scores'][arm]
                if len(actual['rows'])!=len(source['records']):raise ValueError('source record omitted')
                def compare(a,b,key):
                    nonlocal checks
                    tol=p['audit_tolerances']['MSE_V2' if key in ('MSE_V2','macro_MSE_V2') else 'energy_Wh' if key.endswith('energy_Wh') else 'other_metric_absolute']
                    if abs(D(str(a))-D(b))>D(tol):raise ValueError('reference metric differs:'+key)
                    checks+=1
                for r,row,ref in zip(source['records'],actual['rows'],expected['rows']):
                    if (row['cell_id'],row['operation_index'],row['discharge_index'],row['scored_samples'])!=(r['cell_id'],r['operation_index'],r['discharge_index'],len(r['t'])-1):raise ValueError('record/sample identity differs')
                    primary=mono.predict(r['t'],r['i'],r['v'][0],m['coefficients'],m['tau_s']) if arm.startswith('monotone') else mono.legacy.predict(r,m['coefficients'],m['tau_s'])
                    if hashlib.sha256(('\n'.join(format(v,'.17g') for v in primary)+'\n').encode()).hexdigest()!=row['prediction_sha256']:raise ValueError('prediction hash differs')
                    for a,b in zip(primary,ref['predictions']):
                        if abs(D.from_float(a)-b)>D(p['audit_tolerances']['prediction_V']):raise ValueError('reference prediction differs')
                        predictions+=1
                    for key,value in ref.items():
                        if key=='predictions':continue
                        if key=='scored_charge_domain_extrapolation_samples':
                            if row[key]!=value:raise ValueError('charge-domain diagnostic differs')
                            checks+=1
                        else:compare(row[key],value,key)
                    records+=1
                for key,value in expected.items():
                    if key=='rows':continue
                    if key=='scored_charge_domain_extrapolation_samples':
                        if actual[key]!=value:raise ValueError('charge-domain aggregate differs')
                        checks+=1
                    else:compare(actual[key],value,key)
            for key,value in decisions(case['scores'],p).items():
                if case[key]!=value:raise ValueError('derived decision differs')
        target='INDETERMINATE' if any(c['relative_RC_RMSE_reduction'] is None for c in report['cases']) else 'MET' if all(D(c['relative_RC_RMSE_reduction'])>=D(p['diagnostics']['relative_RMSE_reduction_each_cell']) for c in report['cases']) else 'NOT_MET'
        if report['relative_transfer_target']!=target:raise ValueError('transfer conclusion differs')
        if duplicate_groups(observed,load(HERE/'prior-histories.json')['records']) or report['cross_history_duplicate_groups'] or report['local_new_cell_admitted'] is not True:raise ValueError('new-history admission differs')
    return {**header(registration),'source_admission_sha256':source_sha,'study_sha256':study_sha,'status':'PASS','record_arms_checked':records,'prediction_comparisons':predictions,'metric_comparisons':checks,'reference_numeric_code_is_frozen_separate_Decimal80':True,'shared_decoder_and_written_model':True,'physical_validation':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['seal','evaluate','audit','replay','audit-replay'])
    for key in ('registration','source-admission','study','audit'):parser.add_argument('--'+key+'-sha256')
    args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists() or (HERE/'source-admission.json').exists():raise ValueError('prior source/outcome exists')
        sources();print(exclusive(HERE/'registration.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    # Before any attempt marker or reader invocation, require externally bound source admission.
    source_gate(args.registration_sha256,args.source_admission_sha256);is_audit=args.action in ('audit','audit-replay');replay=args.action in ('replay','audit-replay');path=HERE/'results'/('independent.json' if is_audit else 'study.json')
    if not replay:exclusive(HERE/'results'/('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),{'action':args.action,'registration_sha256':args.registration_sha256,'source_admission_sha256':args.source_admission_sha256})
    result=audit(args.registration_sha256,args.source_admission_sha256,args.study_sha256) if is_audit else evaluate(args.registration_sha256,args.source_admission_sha256)
    if replay:
        if sha(path)!=(args.audit_sha256 if is_audit else args.study_sha256) or path.read_bytes()!=encoded(result):raise ValueError('exact replay differs')
    else:exclusive(path,result)
    print(json.dumps({'status':result['status'],'sha256':sha(path)}))
    if result['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
