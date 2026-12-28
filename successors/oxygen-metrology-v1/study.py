"""Frozen continuous oxygen T/P sensitivity, certificate audit and exact replay."""

import argparse
from functools import lru_cache
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
from fractions import Fraction as F
import enclosure as model
import reference

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1]
VERSION='en02/oxygen-metrology/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','enclosure.py','reference.py','study.py',
       'development.json','tests/README.md','tests/unit/test_enclosure.py')


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('duplicate JSON key')
            result[key]=value
        return result
    return json.loads(path.read_bytes(),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def encoded(value):return (json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,value):
    path.parent.mkdir(exist_ok=True)
    with path.open('xb') as stream:stream.write(encoded(value))
    return sha(path)


def sources():
    contract=load(HERE/'source-contract.json')
    required={'successors/oxygen-observation-v1/observations.json','successors/cubic-gas-thermodynamics-v1/parameters.json',
              'successors/henry-comparison-v1/henry.py','successors/cubic-gas-thermodynamics-v1/eos.py',
              'successors/reactive-mixture-v1/protocol.json','successors/oxygen-observation-v1/results/study.json'}
    if not required<=set(contract['files']):raise ValueError('mandatory source omitted')
    for name,meta in contract['files'].items():
        path=(OWNER/name).resolve()
        if Path(name).is_absolute() or '..' in Path(name).parts or not path.is_relative_to(OWNER):raise ValueError('source escape')
        if sha(path)!=meta['sha256'] or path.stat().st_size!=meta['bytes']:raise ValueError('source drift:'+name)


def checked(freeze):
    if sha(HERE/'freeze.json')!=freeze:raise ValueError('external freeze differs')
    f=load(HERE/'freeze.json')
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('freeze closure differs')
    for name,digest in f['files'].items():
        if sha(HERE/name)!=digest:raise ValueError('frozen file differs:'+name)
    sources();p=load(HERE/'protocol.json')
    if p['version']!=VERSION or p['partition_per_axis']!=16 or p['total_model_cells']!=1536 or p['source_rows']!=[25,26]:raise ValueError('matrix registration differs')
    if p['interaction_kij_exact']!=['-0.05','0','0.05']:raise ValueError('interaction registration differs')
    return p


def inputs():
    source=load(OWNER/'successors/oxygen-observation-v1/observations.json')
    if source['columns']!=['P_total_MPa','T_reported_C','k_reported_MPa'] or len(source['water_mean_rows'])!=26:raise ValueError('source columns/denominator differs')
    admissions=[];observations=[]
    for i,row in enumerate(source['water_mean_rows'],1):
        pressure,celsius,mean=map(F,row);T=celsius+F('273.15');P=pressure*10**6
        admitted=500<=T<=600 and 10000<=P<=12500000
        entry={'observation_id':'Cramer1982-water-'+str(i).zfill(2),'source_row':i,'T_K_exact':str(T),'P_Pa_exact':str(P),
               'reported_mean_Pa_exact':str(mean*10**6),'status':'ADMITTED_SENSITIVITY_ONLY' if admitted else 'OUTSIDE_EXISTING_KERNEL_DOMAIN'}
        admissions.append(entry)
        if admitted:observations.append(entry)
    if [x['source_row'] for x in observations]!=[25,26]:raise ValueError('source admission changed')
    aliases=[]
    for v in load(OWNER/'successors/reactive-mixture-v1/protocol.json')['interaction_scenarios']:
        aliases.append({'interaction_id':v['id'],'oxygen_water_kij':v['kij'] if v['pair']==[1,2] else '0'})
    if len(aliases)!=7:raise ValueError('original card count differs')
    return admissions,observations,aliases,load(OWNER/'successors/cubic-gas-thermodynamics-v1/parameters.json')


def grid(observation):
    T=F(observation['T_K_exact']);P=F(observation['P_Pa_exact'])
    for i,j in itertools.product(range(16),repeat=2):
        yield (T-2+F(i,4),T-2+F(i+1,4),P-68000+8500*j,P-68000+8500*(j+1))


def aggregate(cells,mean):
    lo=min(model.D(c['k_Pa'][0]) for c in cells);hi=max(model.D(c['k_Pa'][1]) for c in cells)
    relative=(F(lo)/F(mean)-1,F(hi)/F(mean)-1)
    screen='OUTSIDE_THROUGHOUT' if relative[1]<-F('.2') or relative[0]>F('.2') else 'WITHIN_THROUGHOUT' if -F('.2')<=relative[0]<=relative[1]<=F('.2') else 'INDETERMINATE'
    return {'k_Pa':[str(lo),str(hi)],'relative_discrepancy_exact':[str(x) for x in relative],'descriptive_screen':screen,
            'physical_model_error_established':False}


def header(freeze):return {'version':VERSION,'freeze_sha256':freeze,'source_contract_sha256':sha(HERE/'source-contract.json'),
    'evidence_class':'model_sensitivity_on_exposed_published_means','new_measurements':0,'new_holdout':False,
    'physical_model_error_established':False,'source_vapor_reduction_reconstructed':False,'operating_authority':'none'}


def capture(freeze):
    p=checked(freeze);admissions,observations,aliases,card=inputs();kernel=model.Kernel(card);cases=[]
    for observation in observations:
        for k in p['interaction_kij_exact']:
            case={'observation_id':observation['observation_id'],'interaction_kij':k,'case_id':observation['observation_id']+'/'+k}
            try:
                cells=[kernel.cell(*bounds,k) for bounds in grid(observation)]
                case.update(status='PASS',cells=cells,cell_count=len(cells),**aggregate(cells,observation['reported_mean_Pa_exact']))
            except Exception as exc:case.update(status='FAIL',retained_failure=type(exc).__name__+':'+str(exc))
            cases.append(case)
    views=[{'observation_id':o['observation_id'],**a,'case_id':o['observation_id']+'/'+a['oxygen_water_kij']} for o in observations for a in aliases]
    checked(freeze)
    return {**header(freeze),'status':'PASS' if len(cases)==6 and all(c['status']=='PASS' for c in cases) else 'FAIL',
            'source_admission':admissions,'distinct_published_means':2,'distinct_model_boxes':6,'distinct_water_cells':len(kernel.cache),
            'original_card_views':views,'cases':cases}


def audit(freeze,study_sha):
    p=checked(freeze)
    if sha(HERE/'results/study.json')!=study_sha:raise ValueError('external study differs')
    study=load(HERE/'results/study.json');admissions,observations,aliases,card=inputs()
    if study['status']!='PASS' or study['source_admission']!=admissions:raise ValueError('incomplete accepted source admission')
    expected={(o['observation_id'],k) for o in observations for k in p['interaction_kij_exact']}
    keys=[(c['observation_id'],c['interaction_kij']) for c in study['cases']]
    if len(keys)!=6 or set(keys)!=expected:raise ValueError('model box omitted/duplicated')
    views=[{'observation_id':o['observation_id'],**a,'case_id':o['observation_id']+'/'+a['oxygen_water_kij']} for o in observations for a in aliases]
    if study['original_card_views']!=views or study['distinct_water_cells']!=512:raise ValueError('aliased card/water cell denominator differs')
    path=OWNER/'successors/henry-comparison-v1/henry.py';spec=importlib.util.spec_from_file_location('metrology_parent_point_kernel',path)
    parent=importlib.util.module_from_spec(spec);spec.loader.exec_module(parent)
    ref=reference.Reference(card);certificates=points=cells=0
    @lru_cache(maxsize=4096)
    def point(T,P,k):
        matrix=[['0']*3 for _ in range(3)];matrix[1][2]=matrix[2][1]=k
        return parent.pr_limit(reference.q(T)[0],reference.q(P)[0],card,matrix)['kH_Pa'][1]
    sources_by_id={o['observation_id']:o for o in observations}
    for case in study['cases']:
        observation=sources_by_id[case['observation_id']];k=case['interaction_kij']
        if case['status']!='PASS' or case['cell_count']!=len(case['cells']):raise ValueError('failed/omitted cell')
        if len(case['cells'])!=256:raise ValueError('cell denominator differs')
        for cell,bounds in zip(case['cells'],grid(observation)):
            Tlo,Thi,Plo,Phi=bounds
            if list(map(F,cell['T_K_exact']))!=[Tlo,Thi] or list(map(F,cell['P_Pa_exact']))!=[Plo,Phi]:raise ValueError('cell coverage differs')
            certificates+=ref.audit(cell,k);cells+=1
            witnesses=((Tlo,Plo),(Tlo,Phi),(Thi,Plo),(Thi,Phi),((Tlo+Thi)/2,(Plo+Phi)/2))
            for T,P in witnesses:
                value=point(T,P,k);lo,hi=map(model.D,cell['k_Pa'])
                if not lo<=value<=hi:raise ValueError('parent point outside continuous box')
                points+=1
        for key,value in aggregate(case['cells'],observation['reported_mean_Pa_exact']).items():
            if case[key]!=value:raise ValueError('aggregate discrepancy/screen differs')
    checked(freeze)
    return {**header(freeze),'status':'PASS','study_sha256':study_sha,'model_cells_audited':cells,'distinct_water_cells':512,
            'certificate_predicates':certificates,'parent_point_checks':points,'distinct_parent_point_evaluations':point.cache_info().misses,
            'independent_arithmetic_precision':100,'primary_numeric_code_imported_by_reference':False,
            'shared_written_PR_derivation_and_source_assumptions':True,'point_checks_prove_continuous_coverage':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=('seal','capture','audit','replay','audit-replay'))
    for key in ('freeze','study','audit'):parser.add_argument('--'+key+'-sha256')
    args=parser.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first outcome exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha(HERE/n) for n in FILES}}));return
    checked(args.freeze_sha256);is_audit=args.action.startswith('audit');replay=args.action.endswith('replay')
    path=HERE/'results'/('independent.json' if is_audit else 'study.json')
    if replay and sha(path)!=(args.audit_sha256 if is_audit else args.study_sha256):raise ValueError('external replay outcome differs')
    if not replay:exclusive(HERE/'results'/('first-audit-attempt.json' if is_audit else 'first-capture-attempt.json'),vars(args))
    result=audit(args.freeze_sha256,args.study_sha256) if is_audit else capture(args.freeze_sha256)
    if replay:
        if path.read_bytes()!=encoded(result):raise ValueError('exact-byte replay differs')
    else:exclusive(path,result)
    print(json.dumps({'status':result['status'],'file':path.name,'sha256':sha(path)}),flush=True)
    if result['status']!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
