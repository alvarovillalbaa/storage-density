"""Exclusive binary VLE source sealing,capture,audit and replay."""
import argparse
from decimal import Decimal as D,localcontext
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/oxygen-vle/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','binary.py','reference.py','audit.py','study.py','tests/unit/test_binary.py')
spec=importlib.util.spec_from_file_location('oxygen_vle_evidence_io',HERE.parent/'oxygen-observation-v1/study.py')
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
    _,_,pr,iapws=io.sources();raw=(HERE.parent/'oxygen-observation-v1/results/study.json').read_bytes();audit=load((HERE.parent/'oxygen-observation-v1/results/independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha(raw):raise ValueError('parent observation audit not admitted')
    admitted=[r for r in load(raw)['observation_admission'] if r['calculation_status']=='NOMINAL_REFERENCE_ONLY']
    return load((HERE/'protocol.json').read_bytes()),pr,iapws,admitted


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def build(digest):
    import binary as b
    p,pr,iapws,rows=checked(digest);cases=[]
    with localcontext(b.context()):
        for source in rows:
            T,P=(b.dec(source[key]) for key in ['nominal_T_K_exact','total_P_Pa_exact'])
            for k in p['O2_water_interactions']:
                try:
                    sol=b.solve(lambda q,dense:b.branch(T,P,q,pr,k,dense),p['primary_seed']);psat=b.parent.henry.correlation(T,'O2_g',iapws)['p_sat_Pa'];diag=b.diagnostics(T,P,pr,k,sol,psat,p['TPD_grid'])
                    cases.append(dict(observation_id=source['id'],nominal_T_K=T,total_P_Pa=P,kij=k,solution=sol,diagnostics=diag,nominal_apparent_minus_reported_relative=diag['decomposition']['apparent_source_like_k_Pa']/b.dec(source['reported_k_Pa_exact'])-1))
                except Exception as exc:cases.append(dict(observation_id=source['id'],kij=k,retained_failure=type(exc).__name__+':'+str(exc)))
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),cases=cases,empirical_validation=False,parameters_fitted=False,raw_measurement_holdout=False,
                source_original_reduction_reproduced=False,global_phase_equilibrium_certified=False,temperature_scale_corrected=False,control_authority='none',proof_limits=p['proof_limits'])


def audit(digest,study_sha):
    import audit as a
    p,pr,iapws,rows=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    out=a.check(report,p,pr,iapws,rows);checked(digest)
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
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
