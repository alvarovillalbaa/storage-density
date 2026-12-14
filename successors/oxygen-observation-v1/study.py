"""Exclusive frozen intake and nominal oxygen-reference diagnostics."""
import argparse
from decimal import Decimal as D,localcontext
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1]
VERSION='en02/oxygen-observation/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','observations.json','source-audit.json','sources/Cramer1982-RI8706.pdf','sources/Harvey2003.pdf','oxygen.py','reference.py','audit.py','study.py','tests/unit/test_oxygen.py')
spec=importlib.util.spec_from_file_location('oxygen_frozen_evidence_io',HERE.parent/'henry-comparison-v1/study.py')
io=importlib.util.module_from_spec(spec);spec.loader.exec_module(io)
sha,encoded,load,exclusive=io.sha,io.encoded,io.load,io.exclusive


def sources():
    for rel,b in load((HERE/'source-contract.json').read_bytes())['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined source')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream drift:'+rel)
    for source in load((HERE/'source-audit.json').read_bytes())['documents']:
        raw=(HERE/source['raw_path']).read_bytes()
        if sha(raw)!=source['sha256'] or len(raw)!=source['bytes']:raise ValueError('inspected source changed')
    iapws,_,pr=io.sources()
    return load((HERE/'observations.json').read_bytes()),load((HERE/'protocol.json').read_bytes()),pr,iapws


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def build(digest):
    import oxygen as o
    source,p,pr,iapws=checked(digest);admissions=o.admission(source);states=[];comparisons=[]
    with localcontext(o.henry.context()):
        for row in admissions:
            if row['calculation_status']!='NOMINAL_REFERENCE_ONLY':continue
            T,P,k=(o.dec(row[key]) for key in ['nominal_T_K_exact','total_P_Pa_exact','reported_k_Pa_exact'])
            correlation=o.henry.correlation(T,'O2_g',iapws)
            for key,kij in io.interactions().items():
                identity=row['id']+'/'+key
                try:
                    values={}
                    points=[('nominal',T,P),('saturation',T,correlation['p_sat_Pa'])]
                    points += [('corner/'+str(a)+'/'+str(b),T+a*D(source['reported_instrument_maximum_errors']['temperature_C']),P+b*D(source['reported_instrument_maximum_errors']['total_pressure_MPa'])*D('1e6')) for a,b in [(-1,-1),(-1,1),(1,-1),(1,1)]]
                    for name,t,pressure in points:
                        result=o.prediction(t,pressure,pr,kij);values[name]=result['PR_O2_kH_Pa']
                        states.append(dict(id=identity+'/'+name,T_K=t,P_Pa=pressure,observation_id=row['id'],interaction_id=key,result=result))
                    corners=[v for name,v in values.items() if name.startswith('corner/')]
                    comparisons.append(dict(observation_id=row['id'],interaction_id=key,nominal_T_K=T,total_P_Pa=P,reported_k_Pa=k,nominal_PR_kH_Pa=values['nominal'],
                        nominal_comparison=o.compare(values['nominal'],k,p['descriptive_fractional_screen']),IAPWS_sat_P_Pa=correlation['p_sat_Pa'],IAPWS_kH_Pa_at_nominal_T=correlation['kH_Pa'],
                        PR_mean_pressure_over_PR_sat=values['nominal']/values['saturation'],nominal_reported_mean_over_IAPWS_sat=k/correlation['kH_Pa'],
                        minimum_corner_PR_kH_Pa=min(corners),maximum_corner_PR_kH_Pa=max(corners),corner_values_are_confidence_or_continuous_bounds=False))
                except Exception as exc:comparisons.append(dict(observation_id=row['id'],interaction_id=key,retained_failure=type(exc).__name__+':'+str(exc)))
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),observation_admission=admissions,states=states,comparisons=comparisons,
                source_mean_count=len(admissions),distinct_published_means_compared=2,raw_measurement_holdout=False,empirical_validation=False,parameters_fitted=False,finite_phase_validation=False,
                source_vapor_reduction_reconstructed=False,temperature_scale_corrected=False,control_authority='none',proof_limits=p['proof_limits'])


def audit(digest,study_sha):
    import audit as a
    source,p,pr,iapws=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=a.check(report,source,p,pr,iapws,io.interactions());checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,**out)


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:p.add_argument('--'+key+'-sha256')
    a=p.parse_args()
    if a.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={n:sha((HERE/n).read_bytes()) for n in FILES})))
    elif a.action in ('capture','audit'):
        checked(a.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if a.action=='capture' else 'results/first-audit-attempt.json'),dict(action=a.action,freeze_sha256=a.freeze_sha256,study_sha256=a.study_sha256))
        out=build(a.freeze_sha256) if a.action=='capture' else audit(a.freeze_sha256,a.study_sha256)
        print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out));return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output digest differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
