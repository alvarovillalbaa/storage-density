"""Source-sealed first mixture captures and exact read-only replay."""
import argparse
from decimal import Decimal as D,localcontext
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='en02/reactive-mixture/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','mixture.py','helmholtz.py','audit.py','study.py','tests/unit/test_mixture.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(obj):
    def convert(x):
        if isinstance(x,D):return '0' if x==0 else format(x,'.60E')
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [convert(v) for v in x]
        return x
    return (json.dumps(convert(obj),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def load(raw):
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d:raise ValueError('duplicate JSON key')
            d[k]=v
        return d
    def refuse(_):raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=refuse)
def exclusive(path,obj):
    raw=encoded(obj)
    if len(raw)>4194304:raise ValueError('bounded report exceeded;first claim retained')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    c=load((HERE/'source-contract.json').read_bytes())
    for rel,b in c['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined upstream path')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source path escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream source drift:'+rel)
    prior=load((OWNER/'successors/cubic-gas-thermodynamics-v1/results/independent.json').read_bytes())
    if prior['status']!='PASS':raise ValueError('pure-PR reference audit not admitted')
    return load((OWNER/'successors/cubic-gas-thermodynamics-v1/parameters.json').read_bytes()),load((OWNER/'successors/gas-thermodynamics-v1/reference.json').read_bytes()),load((HERE/'protocol.json').read_bytes())
def variants(protocol):
    out={}
    for row in protocol['interaction_scenarios']:
        k=[['0']*3 for _ in range(3)]
        if row['pair'] is not None:
            i,j=row['pair'];k[i][j]=k[j][i]=row['kij']
        out[row['id']]=k
    return out
def fixed_cases(p,v):
    return [{'temperature_K':T,'pressure_Pa':P,'interaction_id':key,'extent':extent} for T in p['temperatures_K'] for P in p['pressures_Pa'] for key in v for extent in (p['central_extent_grid'] if key=='zero' else ['0.5'])]
def equilibrium_cases(p,v):return [{'temperature_K':T,'pressure_Pa':P,'interaction_id':key} for T in p['temperatures_K'] for P in p['pressures_Pa'] for key in v]
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze digest differs')
    freeze=load(raw)
    if freeze['version']!=VERSION or set(freeze['files'])!=set(FILES):raise ValueError('local source closure differs')
    for rel,h in freeze['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen local source drift:'+rel)
    return sources()
def build(digest):
    import mixture as m
    card,shomate,p=checked(digest);v=variants(p);fixed=[];equilibria=[];ideals=[]
    with localcontext(m.context()):
        standard={T:m.reference(T) for T in p['temperatures_K']}
        for case in fixed_cases(p,v):
            try:
                extent=D(case['extent']);n=[2*(1-extent),1-extent,2*extent];point=m.thermo(case['temperature_K'],case['pressure_Pa'],n,card,v[case['interaction_id']],standard[case['temperature_K']]);fixed.append({'case':case,'point':point})
            except Exception as exc:fixed.append({'case':case,'retained_failure':type(exc).__name__+':'+str(exc)})
        for T in p['temperatures_K']:
            for P in p['pressures_Pa']:
                try:ideals.append({'case':{'temperature_K':T,'pressure_Pa':P},'result':m.equilibrium(T,P,card,v['zero'],standard[T],True)})
                except Exception as exc:ideals.append({'case':{'temperature_K':T,'pressure_Pa':P},'retained_failure':type(exc).__name__+':'+str(exc)})
        for case in equilibrium_cases(p,v):
            try:equilibria.append({'case':case,'result':m.equilibrium(case['temperature_K'],case['pressure_Pa'],card,v[case['interaction_id']],standard[case['temperature_K']])})
            except Exception as exc:equilibria.append({'case':case,'retained_failure':type(exc).__name__+':'+str(exc)})
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),'fixed_states':fixed,'ideal_equilibria':ideals,'equilibria':equilibria,'counts':{'fixed_states':99,'PR_equilibrium_candidates':63,'ideal_equilibria':9},
            'reaction_basis':'Closed parcel initially2mol H2+1mol O2;extent0..1 for2H2+O2->2H2O. Only these3 species and one homogeneous phase are allowed. T,P fixed by external reservoirs;no kinetics or adiabatic thermal balance.',
            'units':{'temperature':'K','total_pressure':'Pa','amount':'mol','chemical_potential':'J/mol','parcel_energy':'J','parcel_entropy':'J/K','extent':'dimensionless'},
            'interaction_evidence':'authored_sensitivity','empirical_validation':False,'control_authority':'none','global_phase_equilibrium_certified':False,
            'limits':['Quadratic PR mixing with assumed binary interactions,not fitted mixture data.','Largest-root mechanical/fixed-composition Gibbs admission does not establish global phase stability.','Bracketed affinity roots and local Gibbs diagnostics are conditional homogeneous stationary candidates,not certified global/multiphase equilibria.','Ideal pressure/mixing entropy and one coherent NIST chemical reference retained;no separate-reservoir work or device performance is substituted.','No radical/other-species chemistry,reaction kinetics,ignition,dissipative device,storage installation or operating authority.']}
def audit(digest,study_sha):
    import audit as a
    card,shomate,p=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=a.check(report,card,shomate,p,variants(p));checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}
def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','capture','audit','replay','audit-replay'))
    for name in ('freeze','study','audit'):p.add_argument('--'+name+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first outcome/attempt exists;cannot seal')
        sources();print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif a.action in ('capture','audit'):
        checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),{'action':a.action,'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256})
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256);print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out));return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output digest differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('first output bytes differ')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0
if __name__=='__main__':raise SystemExit(main())
