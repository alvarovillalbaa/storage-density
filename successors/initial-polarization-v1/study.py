"""Frozen prefix-only conditioning, separate suffix oracle and independent audit."""

import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import conditioning
import reference


HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
PARENT=OWNER/'successors/nasa-voltage-model-v1'
VERSION='en02/initial-polarization/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','conditioning.py','reference.py','study.py',
       'tests/unit/test_conditioning.py','development.json','deviation.json')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,
                      parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))


def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def exclusive(path,value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(value))
    return sha(path)


def imported(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module);return module


def sources():
    contract=load(HERE/'source-contract.json')
    mandatory={'successors/nasa-voltage-model-v1/results/fit.json','successors/nasa-voltage-model-v1/data.py',
               'successors/nasa-discharge-intake-v1.0.1/mat5.py','successors/nasa-discharge-intake-v1.0.1/source/selected-package.zip'}
    if not mandatory<=set(contract['files']):raise ValueError('mandatory producer closure missing')
    for name,meta in contract['files'].items():
        p=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not p.is_relative_to(OWNER):raise ValueError('source escape')
        if sha(p)!=meta['sha256'] or p.stat().st_size!=meta['bytes']:raise ValueError('source drift:'+name)
    return load(HERE/'protocol.json')


def checked(freeze):
    if sha(HERE/'freeze.json')!=freeze:raise ValueError('external freeze hash differs')
    frozen=load(HERE/'freeze.json')
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for name,h in frozen['files'].items():
        if sha(HERE/name)!=h:raise ValueError('frozen local source changed:'+name)
    p=sources()
    if p['version']!=VERSION or p['cells']!=['B0025','B0026','B0027','B0028'] or p['cutoffs_s']!=[30,100,300] or p['common_score_after_elapsed_s']!=300 or p['scored_arms']!=list(conditioning.ARMS):
        raise ValueError('registered matrix/information boundary differs')
    return p


def models():
    fitted=load(PARENT/'results/fit.json')
    choice=next(c for c in fitted['candidates'] if c['model_id']==fitted['selected_candidate_id'])
    if choice['model_id']!='oneRC-tau-100' or float(choice['fit']['tau_s'])!=100:raise ValueError('frozen selected model differs')
    return {'rint':(fitted['baseline']['fit']['chosen']['coefficients'],None),
            'oneRC':(choice['fit']['chosen']['coefficients'],float(choice['fit']['tau_s']))}


def serialize(value):
    if isinstance(value,float):return format(value,'.17g')
    if isinstance(value,dict):return {k:serialize(v) for k,v in value.items()}
    if isinstance(value,list):return [serialize(v) for v in value]
    return value


def header(freeze):
    return {'version':VERSION,'freeze_sha256':freeze,'source_contract_sha256':sha(HERE/'source-contract.json'),
            'parent_global_parameters_refitted':False,'new_measurements':0,'independent_cell_validation':False,
            'physical_initial_polarization_identified':False,'operating_authority':'none'}


def summarize(rows,cells,cutoffs):
    output=[]
    for cell in cells:
        for cutoff in cutoffs:
            subset=[r for r in rows if r['cell_id']==cell and r['cutoff_s']==cutoff and r['numeric_status']=='PASS']
            arms={}
            for arm in conditioning.ARMS:
                mse=math.fsum(float(r['scores'][arm]['MSE_V2']) for r in subset)/len(subset) if subset else None
                arms[arm]={'macro_MSE_V2':None if mse is None else format(mse,'.17g'),
                           'macro_RMSE_V':None if mse is None else format(math.sqrt(mse),'.17g')}
            if subset:
                base=float(arms['oneRC_zero']['macro_RMSE_V'])
                for name in ('oneRC_prefix_state','oneRC_prefix_bias','oneRC_suffix_oracle'):
                    arms[name]['relative_macro_RMSE_reduction_vs_zero']=format(1-float(arms[name]['macro_RMSE_V'])/base,'.17g') if base else None
            output.append({'cell_id':cell,'cutoff_s':cutoff,'complete_records':len(subset),'scores':arms})
    return output


def capture(freeze):
    p=checked(freeze);loader=imported('polarization_source_data',PARENT/'data.py');old_model=imported('polarization_frozen_model',PARENT/'model.py')
    packets=models();access=[];rows=[]
    for cell in p['cells']:
        source=loader.load_cell(cell,p['cells'],access)
        if len(source['records'])!=28 or sum(len(r['t']) for r in source['records'])!=16338:raise ValueError('source matrix differs')
        for record in source['records']:
            path=conditioning.paths(record,old_model,packets)
            for cutoff in p['cutoffs_s']:
                row={'cell_id':cell,'operation_index':record['operation_index'],'discharge_index':record['discharge_index'],
                     'voltage_time_sha256':record['voltage_time_sha256'],'cutoff_s':cutoff}
                try:row.update(serialize(conditioning.evaluate(path,record['v'],cutoff,p['common_score_after_elapsed_s'])))
                except Exception as exc:row.update(numeric_status='FAIL',retained_failure=type(exc).__name__+':'+str(exc))
                rows.append(row)
    checked(freeze)
    accepted=len(rows)==336 and all(r['numeric_status']=='PASS' for r in rows)
    return {**header(freeze),'status':'PASS' if accepted else 'FAIL','source_access':access,'rows':rows,
            'record_cutoff_attempts':len(rows),'source_records_reused':112,
            'cell_cutoff_summary':summarize(rows,p['cells'],p['cutoffs_s']),
            'parent_voltage_hypothesis_unchanged':load(PARENT/'results/evaluation.json')['relative_improvement_hypothesis'],
            'interpretation':'Prefix conditioning uses additional voltage information; suffix oracle uses future labels. Neither identifies physical initial state or validates a new cell cohort.'}


def compare(actual,expected,tolerances,path=''):
    maximum=reference.D(0);count=0
    if isinstance(expected,dict):
        for key,value in expected.items():
            delta,n=compare(actual[key],value,tolerances,path+'/'+key);maximum=max(maximum,delta);count+=n
    elif isinstance(expected,int):
        if actual!=expected:raise ValueError('independent count/index differs:'+path)
    else:
        delta=abs(reference.D(actual)-expected)
        tolerance=reference.D(tolerances['MSE_absolute_V2'] if path.endswith('MSE_V2') else
                              tolerances['normal_equation_absolute'] if path.endswith('normal_equation_residual') else
                              tolerances['gain_absolute'] if path.endswith(('gain_gram','Linf_to_p0_gain','suffix_prediction_Linf_noise_gain')) else
                              tolerances['scalar_or_voltage_absolute_V'])
        if delta>tolerance:raise ValueError('independent numeric mismatch:'+path+':'+str(delta))
        maximum=delta;count=1
    return maximum,count


def audit_values(freeze,study_sha):
    p=checked(freeze);path=HERE/'results/study.json'
    if sha(path)!=study_sha:raise ValueError('external study hash differs')
    study=load(path)
    if study['freeze_sha256']!=freeze or study['status']!='PASS':raise ValueError('unaccepted study')
    keys=[(r['cell_id'],r['operation_index'],r['cutoff_s']) for r in study['rows']]
    if len(keys)!=336 or len(set(keys))!=336:raise ValueError('record/cutoff identities differ')
    rows=dict(zip(keys,study['rows']));loader=imported('polarization_reference_source',PARENT/'data.py');packets=models();access=[]
    maxima=[];comparisons=0;oracle_checks=0;common_suffix_checks=0;summary_inputs={}
    for cell in p['cells']:
        source=loader.load_cell(cell,p['cells'],access)
        for record in source['records']:
            expected=reference.check_record(record,packets,p['cutoffs_s']);starts=set();counts=set()
            for cutoff,value in expected.items():
                actual=rows[(cell,record['operation_index'],cutoff)]
                if actual['voltage_time_sha256']!=record['voltage_time_sha256'] or actual['numeric_status']!='PASS':raise ValueError('source/status binding differs')
                maximum,n=compare(actual,value,p['tolerances']);comparisons+=n;maxima.append(maximum)
                summary_inputs.setdefault((cell,cutoff),[]).append(value['scores'])
                lower=value['scores']['oneRC_suffix_oracle']['MSE_V2']
                if not all(lower<=value['scores'][name]['MSE_V2']+reference.D('1e-60') for name in ('oneRC_zero','oneRC_prefix_state')):
                    raise ValueError('independent oracle projection inequality fails')
                if not actual['oracle_MSE_inequalities_pass']:raise ValueError('primary oracle diagnostic failed')
                oracle_checks+=2;starts.add(actual['score_index_start']);counts.add(actual['scored_samples'])
            if len(starts)!=1 or len(counts)!=1:raise ValueError('cutoffs change scored suffix')
            common_suffix_checks+=1
    if common_suffix_checks!=112 or comparisons!=9744:raise ValueError('independent comparison matrix incomplete:'+str(comparisons))
    expected_summary=summarize(study['rows'],p['cells'],p['cutoffs_s'])
    if expected_summary!=study['cell_cutoff_summary']:raise ValueError('summary differs from complete record rows')
    summary_checks=0;summary_maximum=reference.D(0)
    for row in study['cell_cutoff_summary']:
        entries=summary_inputs[(row['cell_id'],row['cutoff_s'])]
        if row['complete_records']!=len(entries) or len(entries)!=28:raise ValueError('summary denominator differs')
        values={arm:sum((v[arm]['MSE_V2'] for v in entries),reference.D(0))/len(entries) for arm in conditioning.ARMS}
        expected={arm:{'macro_MSE_V2':v,'macro_RMSE_V':v.sqrt()} for arm,v in values.items()}
        base=values['oneRC_zero'].sqrt()
        for arm in ('oneRC_prefix_state','oneRC_prefix_bias','oneRC_suffix_oracle'):
            expected[arm]['relative_macro_RMSE_reduction_vs_zero']=1-values[arm].sqrt()/base
        delta,n=compare(row['scores'],expected,p['tolerances']);summary_checks+=n;summary_maximum=max(summary_maximum,delta)
    if summary_checks!=156:raise ValueError('summary comparison matrix incomplete')
    checked(freeze)
    return {**header(freeze),'status':'PASS','study_sha256':study_sha,'record_cutoff_comparisons':336,
            'numeric_comparisons':comparisons+summary_checks,'record_numeric_comparisons':comparisons,
            'summary_numeric_comparisons':summary_checks,
            'maximum_record_numeric_difference_mixed_units':str(max(maxima)),
            'maximum_summary_numeric_difference_mixed_units':str(summary_maximum),
            'oracle_inequality_checks':oracle_checks,'common_suffix_identity_checks':common_suffix_checks,
            'source_reader_shared':True,'primary_kernel_imported_by_reference':False,
            'reference_precision':70,'independent_scope':'Independent forced states,projections and complete matched-suffix metric aggregates; primary source decoding and written model shared.'}


def audit(freeze,study_sha):
    with reference.localcontext() as context:
        context.prec=70
        return audit_values(freeze,study_sha)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    parser.add_argument('--freeze-sha256');parser.add_argument('--study-sha256');parser.add_argument('--audit-sha256')
    args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    checked(args.freeze_sha256)
    is_audit=args.action in ('audit','audit-replay');replay=args.action in ('replay','audit-replay')
    path=HERE/'results'/('independent.json' if is_audit else 'study.json')
    if replay:
        if sha(path)!=(args.audit_sha256 if is_audit else args.study_sha256):raise ValueError('external replay hash differs')
    else:exclusive(HERE/'results'/('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),
                   {'action':args.action,'freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256})
    value=audit(args.freeze_sha256,args.study_sha256) if is_audit else capture(args.freeze_sha256)
    if replay:
        if path.read_bytes()!=encoded(value):raise ValueError('exact-byte replay differs')
    else:exclusive(path,value)
    print(json.dumps({'status':value['status'],'sha256':sha(path),'file':path.name}))
    if value['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
