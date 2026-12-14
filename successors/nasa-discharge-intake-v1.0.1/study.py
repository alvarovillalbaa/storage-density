"""Exclusive source-bound NASA V/I/T intake;no empirical model fitting."""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import zipfile

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/nasa-discharge-intake/1.0.1'
FILES=('README.md','reference.md','protocol.json','source-contract.json','source-audit.json','development.json','deviation.json','acquisition-plan.json','acquisition.json','schema-probe.json','schema-probe-discharge.json','source/selected-package.zip','source/SOURCE-README.txt','mat5.py','ledger.py','reference.py','study.py','audit.py','tests/unit/test_intake.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda v:(_ for _ in ()).throw(ValueError(v)))
def encoded(data):return (json.dumps(data,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def exclusive(path,data):
    path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(data)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    for name,meta in load((HERE/'source-contract.json').read_bytes())['files'].items():
        rel=Path(name);path=(OWNER/rel).resolve()
        if rel.is_absolute() or '..' in rel.parts or not path.is_relative_to(OWNER):raise ValueError('unconfined source')
        raw=path.read_bytes()
        if sha(raw)!=meta['sha256'] or len(raw)!=meta['bytes']:raise ValueError('source drift:'+name)
    return load((HERE/'protocol.json').read_bytes())
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    frozen=load(raw)
    if frozen['version']!=VERSION or set(frozen['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for name,h in frozen['files'].items():
        if sha((HERE/name).read_bytes())!=h:raise ValueError('frozen local drift:'+name)
    return sources()
def cell_raw(cell):
    with zipfile.ZipFile(HERE/'source/selected-package.zip') as z:
        info=z.getinfo(cell+'.mat')
        if info.file_size>4194304 or info.flag_bits&1:raise ValueError('unsupported source member')
        return z.read(info)
def cell_report(cell,protocol):
    import mat5,ledger
    raw=cell_raw(cell);root=mat5.read(raw)
    if set(root)!={cell}:raise ValueError('source cell/root identity differs')
    ops=root[cell].value[0]['cycle'].value
    if len(ops)>protocol['maximum_operations_per_cell']:raise ValueError('source operation budget exceeded')
    counts=Counter();starts=[];rows=[];chronology=[];previous=None
    for index,op in enumerate(ops,1):
        kind=op['type'].value;counts[kind]+=1;date=op['time'].value;start=[str(ledger.exact(v)) for v in date];starts.append({'operation_index':index,'type':kind,'source_local_date_vector_exact':start})
        if len(date)!=6 or previous is not None and tuple(map(F,start))<previous:chronology.append(index)
        previous=tuple(map(F,start))
        if kind=='discharge':
            row=ledger.discharge(op['data'].value[0],protocol['source_cutoffs_V'][cell]);rows.append({'operation_index':index,'discharge_index':len(rows)+1,'source_ambient_C_exact':[str(ledger.exact(v)) for v in op['ambient_temperature'].value],'source_local_date_vector_exact':start,**row})
    return {'cell_id':cell,'role':protocol['roles'][cell],'member_sha256':sha(raw),'member_bytes':len(raw),'source_operations':len(ops),'operation_counts':dict(sorted(counts.items())),'operation_history':starts,'source_date_order_issue_operation_indices':chronology,'discharges':rows,'timezone_known':False,'prior_physical_history_complete':False,'source_capacity_semantics_resolved':False,'physical_validation':False}
def duplicates(cases):
    result={}
    for field in ['all_channel_fingerprint_sha256','voltage_time_fingerprint_sha256']:
        groups=defaultdict(list)
        for c in cases:
            for row in c.get('discharges',[]):
                if field in row:groups[row[field]].append({'cell_id':c['cell_id'],'discharge_index':row['discharge_index'],'operation_index':row['operation_index']})
        result[field]=[{'sha256':h,'records':items,'cross_cell':len({r['cell_id'] for r in items})>1} for h,items in sorted(groups.items()) if len(items)>1]
    return result
def build(digest):
    p=checked(digest);cases=[]
    for cell in p['cells']:
        try:row=cell_report(cell,p)
        except Exception as exc:row={'cell_id':cell,'retained_failure':type(exc).__name__+':'+str(exc)}
        cases.append(row)
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),'cases':cases,'duplicate_groups':duplicates(cases),'measurement_source':'NASA PCoE source-labeled physical battery records;not newly conducted laboratory experiments.','source_histories_newly_acquired':2,'new_laboratory_experiments':0,'model_or_parameters_fitted':False,'reserved_partition_quality_exposed':True,'untouched_confirmatory_holdout':False,'model_voltage_energy_thermal_or_life_validated':False,'physical_interpolation_accuracy_established':False,'redistribution_license_established':False,'hardware_or_operating_authority':'none','proof_limits':p['limits']}
def audit(digest,study_sha):
    import audit as checker
    p=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report binding differs')
    out=checker.check(report,p);checked(digest);return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:parser.add_argument('--'+key+'-sha256')
    a=parser.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha((HERE/n).read_bytes()) for n in FILES}}))
    elif a.action in ('capture','audit'):
        p=checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out))
        if len(encoded(out))>p['maximum_report_bytes']:raise ValueError('report exceeds resource budget;first output retained')
        return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes();expected=a.study_sha256 if a.action=='replay' else a.audit_sha256
        if sha(raw)!=expected:raise ValueError('first result differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('byte-exact replay differs')
        print('PASS exact '+a.action+' '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())
