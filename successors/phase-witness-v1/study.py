"""Source-sealed all-root phase screens and constructive finite split attempts."""
import argparse
from decimal import Decimal as D,localcontext
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
OWNER=HERE.parents[1]
VERSION='en02/phase-witness/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','phase.py','reference.py','audit.py','study.py','tests/unit/test_phase.py')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(obj):
    def convert(x):
        if isinstance(x,D):return '0' if x==0 else format(x,'.60E')
        if isinstance(x,dict):return {k:convert(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [convert(v) for v in x]
        return x
    return (json.dumps(convert(obj),indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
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
    if len(raw)>8388608:raise ValueError('bounded report exceeded;first claim retained')
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)
def sources():
    c=load((HERE/'source-contract.json').read_bytes())
    for rel,b in c['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined source path')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream drift:'+rel)
    prior=load((OWNER/'successors/reactive-mixture-v1/results/study.json').read_bytes());audit=load((OWNER/'successors/reactive-mixture-v1/results/independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha((OWNER/'successors/reactive-mixture-v1/results/study.json').read_bytes()):raise ValueError('prior mixture admission differs')
    return load((OWNER/'successors/cubic-gas-thermodynamics-v1/parameters.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),prior
def variants(p):
    out={}
    for v in p['interaction_scenarios']:
        k=[['0']*3 for _ in range(3)]
        if v['pair'] is not None:
            i,j=v['pair'];k[i][j]=k[j][i]=v['kij']
        out[v['id']]=k
    return out
def daughters(p):
    import phase
    return [{'id':'pure-H2','composition':['1','0','0']},{'id':'pure-O2','composition':['0','1','0']},{'id':'pure-water','composition':['0','0','1']},{'id':'barycenter','composition':['1/3']*3}]+[{'id':'recipe-'+x,'composition':list(phase.recipe(x))} for x in p['daughter_recipe_extents']]
def cases(p,prior):
    import phase
    rows=[{'id':'bulk/'+T+'/'+P+'/'+key+'/'+x,'temperature_K':T,'pressure_Pa':P,'interaction_id':key,'composition':list(phase.recipe(x)),'source':'authored_bulk_recipe','recipe_extent':x} for T in p['temperatures_K'] for P in p['pressures_Pa'] for key in variants(p) for x in p['bulk_recipe_extents']]
    for row in prior['equilibria']:
        c=row['case'];n=list(map(F,row['result']['point']['n_mol']));N=sum(n)
        rows.append({'id':'prior-stationary/'+c['temperature_K']+'/'+c['pressure_Pa']+'/'+c['interaction_id'],'temperature_K':c['temperature_K'],'pressure_Pa':c['pressure_Pa'],'interaction_id':c['interaction_id'],'composition':[str(v/N) for v in n],'source':'exposed_prior_stationary_candidate'})
    return rows
def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze digest differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('local frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('local frozen drift:'+rel)
    return sources()
def build(digest):
    import phase
    card,p,prior=checked(digest);v=variants(p);ds=daughters(p);screens=[];table={};limit=D(p['negative_margin_over_RT'])
    def intern(T,P,key,composition):
        composition=[str(F(x)) for x in composition];case={'temperature_K':T,'pressure_Pa':P,'interaction_id':key,'composition':composition};sid=sha(encoded(case))
        if sid not in table:
            try:table[sid]={'case':case,'point':phase.state(T,P,composition,card,v[key])}
            except Exception as exc:table[sid]={'case':case,'retained_failure':type(exc).__name__+':'+str(exc)}
        if 'retained_failure' in table[sid]:raise ArithmeticError('retained EOS state failure:'+sid)
        return sid,table[sid]['point']
    for T in p['temperatures_K']:
        for P in p['pressures_Pa']:
            for key in v:
                for d in ds:
                    try:intern(T,P,key,d['composition'])
                    except ArithmeticError:pass
    for case in cases(p,prior):
        try:
            T,P,key=case['temperature_K'],case['pressure_Pa'],case['interaction_id'];sid,point=intern(T,P,key,case['composition']);trials=[];attempts=[]
            trial_compositions=[*ds]
            if not any(d['composition']==case['composition'] for d in ds):trial_compositions.append({'id':'reference-composition','composition':case['composition']})
            for daughter in trial_compositions:
                dsid,dp=intern(T,P,key,daughter['composition'])
                for index,root in enumerate(dp['roots']):
                    if root['mechanically_stable']:trials.append({'daughter_id':daughter['id'],'state_id':dsid,'root_index':index,'TPD_over_RT':phase.tpd(point,dp,index)})
            best=min(range(len(trials)),key=lambda i:trials[i]['TPD_over_RT']);candidate=trials[best]
            if candidate['TPD_over_RT']<-limit:
                dp=table[candidate['state_id']]['point']
                for step in p['finite_amount_fractions_of_max']:
                    try:
                        beta,q=phase.lever(case['composition'],dp['composition_exact'],step);rsid,rp=intern(T,P,key,q);delta=phase.split_delta(point,dp,candidate['root_index'],rp,beta)
                        attempts.append({'fraction_of_max':step,'beta_exact':beta,'remainder_state_id':rsid,'delta_G_over_RT_per_mol_feed':delta})
                    except Exception as exc:attempts.append({'fraction_of_max':step,'retained_failure':type(exc).__name__+':'+str(exc)})
            valid=[i for i,a in enumerate(attempts) if 'retained_failure' not in a];best_attempt=min(valid,key=lambda i:attempts[i]['delta_G_over_RT_per_mol_feed']) if valid else None
            witness=best_attempt is not None and attempts[best_attempt]['delta_G_over_RT_per_mol_feed']<-limit
            status='LOWER_G_SPLIT_WITNESS' if witness else 'NEGATIVE_TPD_FINITE_STEPS_INCONCLUSIVE' if attempts else 'NO_WITNESS_IN_REGISTERED_TRIAL_SET'
            screens.append({'case':case,'reference_state_id':sid,'trials':trials,'minimum_trial_index':best,'finite_attempts':attempts,'best_finite_attempt_index':best_attempt,'status':status})
        except Exception as exc:screens.append({'case':case,'retained_failure':type(exc).__name__+':'+str(exc)})
    checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),'states':table,'screens':screens,'scheduled_screens':483,'scheduled_bulk_screens':420,'scheduled_prior_screens':63,'base_unique_states_before_complements':1008,
            'model':'Original PR mixing,all physical roots,minimum G at fixed composition as reference.TPD trial grid then exact-feasible finite split attempts.No new reaction-equilibrium solve.',
            'pressure_extension':'New explicit kernel admits0.01..5MPa at500..1000K;previous<=1MPa mixture kernel/captures unchanged.New3/5MPa anchors are authored model tests,not accuracy or operating envelopes.',
            'units':{'temperature':'K','pressure':'Pa','composition':'exact mole fractions','beta':'molar phase fraction of one-mole feed','TPD':'dimensionless per RT','split_G_change':'dimensionless per RT per mole feed'},
            'interaction_evidence':'authored_sensitivity','global_stability_certified':False,'globally_optimized_phase_equilibrium':False,'empirical_validation':False,'control_authority':'none',
            'limits':['A feasible independently checked negative split is a model counterexample to global stability,not a globally optimized phase equilibrium.','No witness in the registered finite trial set does not prove stability.','Bulk recipes freeze species amounts for phase screening;prior63 stationary compositions are exposed inputs,not new reaction-equilibrium confirmations.','No empirical mixture/liquid calibration,kinetics,phase-formation rate,device or operating authority.']}
def audit(digest,study_sha):
    import audit as a
    card,p,prior=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external first study digest differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=a.check(report,card,p,prior);checked(digest)
    return {'version':VERSION,'freeze_sha256':digest,'study_sha256':study_sha,**out}
def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','capture','audit','replay','audit-replay'))
    for name in ('freeze','study','audit'):p.add_argument('--'+name+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first attempt/outcome exists;cannot seal')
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
