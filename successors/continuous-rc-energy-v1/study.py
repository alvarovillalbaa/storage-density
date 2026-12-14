"""Exclusive frozen circuit-energy study, audit and byte replay."""

import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import energy
import reference


HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
PARENT=OWNER/'successors/nasa-voltage-model-v1'
VERSION='en02/continuous-rc-energy/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','energy.py','reference.py','study.py',
       'tests/unit/test_energy.py','development.json','deviation.json')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    def pairs(items):
        output={}
        for key,value in items:
            if key in output:raise ValueError('duplicate JSON key')
            output[key]=value
        return output
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,
                      parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))


def encoded(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def exclusive(path,value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(value))
    return sha(path)


def imported(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


def sources():
    contract=load(HERE/'source-contract.json')
    mandatory={str((PARENT/'results/fit.json').relative_to(OWNER)),str((PARENT/'data.py').relative_to(OWNER)),
               'successors/nasa-discharge-intake-v1.0.1/source/selected-package.zip',
               'successors/nasa-discharge-intake-v1.0.1/mat5.py'}
    if not mandatory<=set(contract['files']):raise ValueError('mandatory source closure missing')
    for name,meta in contract['files'].items():
        p=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not p.is_relative_to(OWNER):raise ValueError('source escape')
        if sha(p)!=meta['sha256'] or p.stat().st_size!=meta['bytes']:raise ValueError('source drift:'+name)
    return load(HERE/'protocol.json')


def checked(freeze):
    if sha(HERE/'freeze.json')!=freeze:raise ValueError('external freeze hash mismatch')
    frozen=load(HERE/'freeze.json')
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('freeze closure differs')
    for name,digest in frozen['files'].items():
        if sha(HERE/name)!=digest:raise ValueError('frozen local drift:'+name)
    p=sources()
    if p['version']!=VERSION or p['cells']!=['B0025','B0026','B0027','B0028'] or p['models']!=['rint','oneRC']:
        raise ValueError('registered matrix differs')
    if p['primary']!={'Taylor_degree':20,'maximum_substep_h_over_tau':.25,'maximum_substeps_per_original_interval':4096,
                       'summation':'math.fsum','quadrature':'Exact monomial integration of analytic polynomial approximation'}:
        raise ValueError('registered numerical method differs')
    return p


def models():
    fit=load(PARENT/'results/fit.json')
    candidate=next(c for c in fit['candidates'] if c['model_id']==fit['selected_candidate_id'])
    if candidate['model_id']!='oneRC-tau-100' or float(candidate['fit']['tau_s'])!=100:
        raise ValueError('frozen fitted model identity differs')
    return {'rint':(fit['baseline']['fit']['chosen']['coefficients'],None),
            'oneRC':(candidate['fit']['chosen']['coefficients'],float(candidate['fit']['tau_s']))}


def summarize_record(record,coefficients,tau,old_model,tolerances):
    a1,a2,r0=map(float,coefficients[:3]);rp=float(coefficients[3]) if tau is not None else 0.
    q=z=0.;predicted=[record['v'][0]];transfers={k:[] for k in energy.TRANSFERS}
    maximum_balance=maximum_tail=0.;minimum_loss=0.;substeps=0
    for j in range(1,len(record['t'])):
        value=energy.interval(q=q,z=z,i0=record['i'][j-1],i1=record['i'][j],h=record['t'][j]-record['t'][j-1],
                              v0=record['v'][0],initial_i=record['i'][0],a1=a1,a2=a2,r0=r0,rp=rp,tau=tau)
        q,z=value['q'],value['z']
        for key in transfers:transfers[key].append(value[key])
        maximum_balance=max(maximum_balance,abs(value['balance_Wh']))
        minimum_loss=min(minimum_loss,value['ohmic_Wh'],value['rc_resistor_Wh'])
        maximum_tail=max(maximum_tail,value['local_state_Taylor_tail_estimate']);substeps+=value['substeps']
        predicted.append(energy.voltage(q,z,record['i'][j],record['v'][0],record['i'][0],a1,a2,r0,rp))
    result={key:math.fsum(values) for key,values in transfers.items()}
    source_primitive=energy.primitive(q,record['v'][0],record['i'][0],a1,a2,r0)
    parent=old_model.predict(record,coefficients,tau)
    node_error=max(abs(a-b) for a,b in zip(predicted,parent))
    old_energy=old_model.energy(record['t'],parent,record['i'])
    observed=old_model.energy(record['t'],record['v'],record['i'])
    if observed<=0:raise ValueError('positive benchmark terminal energy required')
    result.update(q=q,z=z,parent_sample_linear_energy_Wh=old_energy,source_sample_linear_energy_Wh=observed,
                  source_primitive_difference_Wh=result['source_Wh']-source_primitive,
                  continuous_minus_parent_Wh=result['terminal_Wh']-old_energy,
                  continuous_terminal_energy_relative_error=result['terminal_Wh']/observed-1,
                  parent_terminal_energy_relative_error=old_energy/observed-1,
                  balance_Wh=math.fsum([result['source_Wh'],-result['terminal_Wh'],-result['ohmic_Wh'],
                                        -result['rc_resistor_Wh'],-result['storage_change_Wh']]),
                  omitted_storage_balance_Wh=math.fsum([result['source_Wh'],-result['terminal_Wh'],
                                                        -result['ohmic_Wh'],-result['rc_resistor_Wh']]),
                  maximum_parent_node_voltage_difference_V=node_error,
                  maximum_original_interval_balance_Wh=maximum_balance,minimum_original_interval_loss_Wh=minimum_loss,
                  maximum_local_state_Taylor_tail_estimate=maximum_tail)
    passed=(maximum_balance<=float(tolerances['primary_interval_balance_absolute_Wh']) and
            minimum_loss>=-float(tolerances['primary_loss_negative_tolerance_Wh']) and
            node_error<=float(tolerances['parent_node_voltage_absolute_V']) and
            abs(result['source_primitive_difference_Wh'])<=float(tolerances['record_energy_absolute_Wh']) and
            abs(result['balance_Wh'])<=float(tolerances['record_energy_absolute_Wh']))
    return {'numeric_status':'PASS' if passed else 'FAIL','original_samples':len(record['t']),
            'original_intervals':len(record['t'])-1,'numerical_substeps':substeps,
            'values':{key:format(value,'.17g') for key,value in result.items()}}


def header(freeze):
    return {'version':VERSION,'freeze_sha256':freeze,'source_contract_sha256':sha(HERE/'source-contract.json'),
            'new_measurements':0,'parameters_refitted':False,'physical_validation':False,'operating_authority':'none'}


def capture(freeze):
    p=checked(freeze);loader=imported('energy_source_data',PARENT/'data.py');old_model=imported('frozen_voltage_model',PARENT/'model.py')
    access=[];rows=[];model_packets=models();metadata=[]
    for cell in p['cells']:
        source=loader.load_cell(cell,p['cells'],access)
        if len(source['records'])!=28 or sum(len(r['t']) for r in source['records'])!=16338:
            raise ValueError('registered source denominator differs')
        metadata.append(loader.metadata(source))
        for record in source['records']:
            for model_id,(coefficients,tau) in model_packets.items():
                row={'cell_id':cell,'operation_index':record['operation_index'],'discharge_index':record['discharge_index'],
                     'voltage_time_sha256':record['voltage_time_sha256'],'model_id':model_id}
                try:row.update(summarize_record(record,coefficients,tau,old_model,p['tolerances']))
                except Exception as exc:row.update(numeric_status='FAIL',retained_failure=type(exc).__name__+':'+str(exc))
                rows.append(row)
    accepted=len(rows)==224 and all(r['numeric_status']=='PASS' for r in rows)
    checked(freeze)
    return {**header(freeze),'status':'PASS' if accepted else 'FAIL','source_access':access,'source_metadata':metadata,
            'rows':rows,'record_model_count':len(rows),'source_discharge_records':112,
            'original_intervals_per_model':65240,'original_samples_per_model':65352,
            'parent_voltage_hypothesis_unchanged':load(PARENT/'results/evaluation.json')['relative_improvement_hypothesis'],
            'interpretation':'Continuous passive-circuit arithmetic only; source trend and storage are not identified chemical/thermal quantities.'}


def audit(freeze,study_sha):
    p=checked(freeze);path=HERE/'results/study.json'
    if sha(path)!=study_sha:raise ValueError('external study hash mismatch')
    study=load(path)
    if study['freeze_sha256']!=freeze or study['status']!='PASS':raise ValueError('study not numerically accepted')
    keys=[(r['cell_id'],r['operation_index'],r['model_id']) for r in study['rows']]
    if len(keys)!=224 or len(set(keys))!=224:raise ValueError('record-model denominator/identity differs')
    observed={(r['cell_id'],r['operation_index'],r['model_id']):r for r in study['rows']}
    loader=imported('independent_energy_source_data',PARENT/'data.py');packets=models();access=[];checks=intervals=0
    maxima={};maximum_interval=reference.D(0);rows=[]
    for cell in p['cells']:
        source=loader.load_cell(cell,p['cells'],access)
        for record in source['records']:
            for model_id,(coefficients,tau) in packets.items():
                actual=observed[(cell,record['operation_index'],model_id)]
                expected=reference.record(record,coefficients,tau)
                differences={}
                for key,value in expected.items():
                    if key in ('maximum_original_interval_balance_Wh','minimum_original_interval_loss_Wh','balance_Wh'):continue
                    delta=abs(reference.D(actual['values'][key])-value)
                    tolerance=reference.D(p['tolerances']['final_state_absolute'] if key in ('q','z') else p['tolerances']['record_energy_absolute_Wh'])
                    if delta>tolerance:raise ValueError('independent energy/state mismatch:'+str((cell,record['operation_index'],model_id,key,delta)))
                    maxima[key]=max(maxima.get(key,reference.D(0)),delta);differences[key]=str(delta);checks+=1
                maximum_interval=max(maximum_interval,expected['maximum_original_interval_balance_Wh'])
                if expected['maximum_original_interval_balance_Wh']>reference.D(p['tolerances']['independent_interval_balance_absolute_Wh']):
                    raise ValueError('independent original-interval balance fails')
                if expected['minimum_original_interval_loss_Wh'] < -reference.D(p['tolerances']['independent_interval_balance_absolute_Wh']):
                    raise ValueError('independent negative passive loss')
                if actual['original_intervals']!=len(record['t'])-1 or actual['voltage_time_sha256']!=record['voltage_time_sha256']:
                    raise ValueError('source record binding differs')
                intervals+=len(record['t'])-1
                rows.append({'cell_id':cell,'operation_index':record['operation_index'],'model_id':model_id,
                             'maximum_absolute_record_difference':str(max(differences.values(),key=reference.D))})
    if intervals!=130480 or len(rows)!=224:raise ValueError('independent matrix incomplete')
    checked(freeze)
    return {**header(freeze),'status':'PASS','study_sha256':study_sha,'record_model_comparisons':len(rows),
            'numeric_comparisons':checks,'original_interval_energy_identities':intervals,
            'maximum_independent_interval_balance_Wh':str(maximum_interval),
            'maximum_absolute_differences':{key:str(v) for key,v in maxima.items()},'rows':rows,
            'primary_numerical_code_imported_by_reference':False,'shared_source_reader':True,
            'independent_scope':'Closed moments/primitive on original intervals; complete-record totals/states compared with primary.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    parser.add_argument('--freeze-sha256');parser.add_argument('--study-sha256');parser.add_argument('--audit-sha256')
    args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim already exists')
        sources()
        print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    checked(args.freeze_sha256)
    is_audit=args.action in ('audit','audit-replay');replay=args.action in ('replay','audit-replay')
    name='independent.json' if is_audit else 'study.json';path=HERE/'results'/name
    if replay:
        expected=args.audit_sha256 if is_audit else args.study_sha256
        if sha(path)!=expected:raise ValueError('external replay result hash mismatch')
    else:
        exclusive(HERE/'results'/('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),
                  {'action':args.action,'freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256})
    value=audit(args.freeze_sha256,args.study_sha256) if is_audit else capture(args.freeze_sha256)
    if replay:
        if path.read_bytes()!=encoded(value):raise ValueError('exact-byte replay differs')
    else:exclusive(path,value)
    print(json.dumps({'status':value['status'],'path':name,'sha256':sha(path)}))
    if value['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':
    main()
