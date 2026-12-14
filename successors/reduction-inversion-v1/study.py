"""Exclusive exact inverse-processing capture with externally bound replay."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/reduction-inversion/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','source-audit.json','development.json','deviation.json','intervals.py','reduction.py','study.py','audit.py','tests/unit/test_reduction.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load(raw):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key:'+k)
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
        if sha((HERE/name).read_bytes())!=h:raise ValueError('local frozen drift:'+name)
    return sources()
def inputs():
    parent=load((OWNER/'successors/binary-composition-v1/results/study.json').read_bytes());vle=load((OWNER/'successors/oxygen-vle-v1/results/study.json').read_bytes());observed=load((OWNER/'successors/oxygen-observation-v1/observations.json').read_bytes());by={(r['observation_id'],r['kij']):r for r in vle['cases']};rows=[]
    for c in parent['cases']:
        t=c['certificate']['theorem'];k=(c['observation_id'],c['kij']);source=by[k];number=int(c['observation_id'].rsplit('-',1)[1]);P,C,K=map(F,observed['water_mean_rows'][number-1]);x=t['liquid_O2_interval_exact'];guide=F(source['solution']['liquid_O2_fraction']);proxy=F(source['diagnostics']['decomposition']['apparent_source_like_k_Pa']);vapor=F(source['diagnostics']['decomposition']['source_like_vapor_O2_fraction'])
        if c['certificate']['status']!='CERTIFIED_MODEL_PHASE_PAIR' or t['status']!='VERIFIED_MODEL_PHASE_PAIR_CONDITIONS' or not t['model_phase_pair_enclosed'] or not t['model_phase_pair_unique'] or t['errors']:raise ValueError('parent phase premises not admitted')
        if F(c['frozen_proxy_reference_Pa'])!=proxy or not F(x[0])<guide<F(x[1]) or F(source['total_P_Pa'])!=P*10**6 or F(source['nominal_T_K'])!=C+F('273.15'):raise ValueError('parent alignment differs')
        rows.append({'observation_id':k[0],'kij':k[1],'nominal_T_K_exact':str(C+F('273.15')),'total_P_Pa_exact':str(P*10**6),'reported_mean_Pa_exact':str(K*10**6),'liquid_O2_interval_exact':x,'frozen_numerator_Pa_exact':str(proxy*guide),'frozen_vapor_O2_fraction_exact':str(vapor),'source_mean_is_exact_physical_value':False,'parent_proofs_reused_not_recomputed':True})
    if len(rows)!=6 or len({(r['observation_id'],r['kij']) for r in rows})!=6:raise ValueError('six distinct exposed cases required')
    return rows
def build(digest):
    from reduction import invert
    p=checked(digest);cases=[]
    for row in inputs():
        result=invert(row['total_P_Pa_exact'],row['reported_mean_Pa_exact'],row['liquid_O2_interval_exact'],row['frozen_numerator_Pa_exact'],row['frozen_vapor_O2_fraction_exact'],p['fugacity_multipliers_exact'])
        cases.append({'input':row,'inverse':result,'original_source_reduction_reconstructed':False,'physical_validation':False,'source_or_model_parameters_fitted':False})
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),'cases':cases,'scope':'Exact conditional inversion on inherited model composition boxes and exact serialized processing benchmarks. No original chart reconstruction or physical-error bound.','new_observations':0,'independent_holdout':False,'source_or_model_parameters_fitted':False,'measurement_uncertainty_propagated':False,'physical_validation':False,'physical_accuracy_certified':False,'operating_authority':'none','formal_proof_checker':False,'proof_limits':p['limits']}
def audit(digest,study_sha):
    import audit as checker
    p=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report binding differs')
    out=checker.check(report,p,inputs());checked(digest);return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}
def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for name in ['freeze','study','audit']:parser.add_argument('--'+name+'-sha256')
    a=parser.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{n:sha((HERE/n).read_bytes()) for n in FILES}}))
    elif a.action in ('capture','audit'):
        p=checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        result=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),result))
        if len(encoded(result))>p['maximum_report_bytes']:raise ValueError('report budget exceeded;first output retained')
        return int(a.action=='audit' and result['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes();expected=a.study_sha256 if a.action=='replay' else a.audit_sha256
        if sha(raw)!=expected:raise ValueError('first output differs')
        result=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(result):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())
