"""Exclusive frozen all-volume binary supporting-plane study."""
import argparse
import importlib.util
from pathlib import Path
from fractions import Fraction as F
from interval import I

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/binary-global/1.0.0'
FILES=('README.md','reference.md','protocol.json','source-contract.json','development.json','interval.py','bounds.py','reference.py','study.py','tests/unit/test_bounds.py')
spec=importlib.util.spec_from_file_location('binary_global_evidence_io',HERE.parent/'oxygen-vle-v1/study.py');io=importlib.util.module_from_spec(spec);spec.loader.exec_module(io)
sha,encoded,load,exclusive=io.sha,io.encoded,io.load,io.exclusive


def sources():
    for rel,b in load((HERE/'source-contract.json').read_bytes())['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined source')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream drift:'+rel)
    _,pr,_,_=io.sources();raw=(HERE.parent/'oxygen-vle-v1/results/study.json').read_bytes();audit=load((HERE.parent/'oxygen-vle-v1/results/independent.json').read_bytes())
    if audit['status']!='PASS' or audit['study_sha256']!=sha(raw):raise ValueError('parent VLE audit not admitted')
    return load((HERE/'protocol.json').read_bytes()),pr,load(raw)['cases']


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def build(digest):
    import bounds as b
    p,pr,source=checked(digest);cases=[]
    for old in source:
        try:
            params=b.coefficients(old['nominal_T_K'],old['total_P_Pa'],pr,old['kij']);mu,guides,endpoints=b.planes_and_guides(old,params);cert=b.certificate(params,mu,guides,p)
            upper=max(F(v['plane_gap_G_over_RT'][1]) for v in endpoints);gap=(I(F(p['epsilon_G_over_RT']))+I(upper)).hi if cert['status']=='CERTIFIED_EPSILON_PLANE' else None
            cases.append(dict(observation_id=old['observation_id'],kij=old['kij'],plane_exact=mu,guides=guides,endpoint_gaps=endpoints,certificate=cert,
                              candidate_global_gap_upper_G_over_RT=str(gap) if gap is not None else None,empirical_validation=False,exact_coexistence_certified=False))
        except Exception as exc:cases.append(dict(observation_id=old['observation_id'],kij=old['kij'],retained_failure=type(exc).__name__+':'+str(exc)))
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),cases=cases,
                empirical_validation=False,physical_uncertainty_certified=False,exact_coexistence_certified=False,control_authority='none',proof_limits=p['proof_limits'])


def audit(digest,study_sha):
    import bounds as b
    import reference as r
    p,pr,source=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external study differs')
    report=load(raw)
    if report['version']!=VERSION or report['freeze_sha256']!=digest or report['source_contract_sha256']!=sha((HERE/'source-contract.json').read_bytes()):raise ValueError('report identity differs')
    checks=0;errors=[];out=[]
    expected={(x['observation_id'],x['kij']) for x in source};seen={(x.get('observation_id'),x.get('kij')) for x in report['cases']};checks+=1
    if len(report['cases'])!=6 or seen!=expected:errors.append('complete_six_cases')
    for record in report['cases']:
        try:
            old=next(x for x in source if (x['observation_id'],x['kij'])==(record['observation_id'],record['kij']));params=b.coefficients(old['nominal_T_K'],old['total_P_Pa'],pr,old['kij']);v=r.check_case(record,params,old,p);checks+=v['checks'];errors.extend(v['errors']);out.append(dict(observation_id=record['observation_id'],kij=record['kij'],**v))
        except (KeyError,ValueError,ArithmeticError,StopIteration) as exc:errors.append(type(exc).__name__+':'+str(exc))
    for k in ['empirical_validation','physical_uncertainty_certified','exact_coexistence_certified']:
        checks+=1
        if report.get(k) is not False:errors.append('unsupported_claim:'+k)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,status='PASS' if not errors else 'FAIL',checks=checks,errors=errors,reference_cases=out,
                certified_cases=sum(v['certified'] for v in out),empirical_validation=False,trust_boundary='Directed Decimal elementary arithmetic and interval jets shared by both expressions;complete-leaf readback and analytic-tail proofs,not a second independent interval library.')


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
        raw=encoded(out);print(exclusive(HERE/('results/study.json' if a.action=='capture' else 'results/independent.json'),out))
        if len(raw)>8*1024*1024:raise ValueError('report exceeds registered8MiB budget;first output retained')
        return int(a.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if a.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(a.study_sha256 if a.action=='replay' else a.audit_sha256):raise ValueError('first output differs')
        out=build(a.freeze_sha256) if a.action=='replay' else audit(a.freeze_sha256,a.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+a.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
