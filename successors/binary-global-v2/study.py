"""Exclusive capture and exact replay of the frozen global-bound successor."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path
import sys
from parent import io,I

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/binary-global/2.0.0'
PARENT_FREEZE='687b5fdbd5a8fa9979e62e9289a5898803c1691a2e3019a1b677b9e39ff04e65'
FILES=('README.md','reference.md','protocol.json','source-contract.json','deviation.json','development.json','parent.py','bounds.py','reference.py','study.py','tests/unit/test_bounds.py')
sha,load=io.sha,io.load


def encoded(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def exclusive(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);raw=encoded(obj)
    with path.open('xb') as f:f.write(raw)
    return sha(raw)


def sources():
    contract=load((HERE/'source-contract.json').read_bytes())
    for rel,b in contract['files'].items():
        p=Path(rel)
        if p.is_absolute() or '..' in p.parts or not p.parts or p.parts[0]!='successors':raise ValueError('unconfined source')
        p=(OWNER/p).resolve()
        if not p.is_relative_to(OWNER):raise ValueError('source escape')
        raw=p.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream drift:'+rel)
    _,pr,cases=io.checked(PARENT_FREEZE)
    audit=load((HERE.parent/'binary-global-v1/results/independent.json').read_bytes())
    if audit['status']!='PASS' or audit['certified_cases']!=0:raise ValueError('parent indeterminate outcome not retained')
    return load((HERE/'protocol.json').read_bytes()),pr,cases


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for rel,h in f['files'].items():
        if sha((HERE/rel).read_bytes())!=h:raise ValueError('frozen source drift:'+rel)
    return sources()


def build(digest,progress=False):
    import bounds as b
    p,pr,sources=checked(digest);cases=[]
    for old in sources:
        try:
            params=b.coefficients(old['nominal_T_K'],old['total_P_Pa'],pr,old['kij']);mu,guides,endpoints=b.planes_and_guides(old,params);cert=b.certificate(params,mu,guides,p)
            upper=max(F(v['plane_gap_G_over_RT'][1]) for v in endpoints);gap=(I(F(p['epsilon_G_over_RT']))+I(upper)).hi if cert['status']=='CERTIFIED_EPSILON_PLANE' else None
            record=dict(observation_id=old['observation_id'],kij=old['kij'],plane_exact=mu,guides=guides,endpoint_gaps=endpoints,certificate=cert,candidate_global_gap_upper_G_over_RT=str(gap) if gap is not None else None,empirical_validation=False,exact_coexistence_certified=False)
        except Exception as exc:record=dict(observation_id=old['observation_id'],kij=old['kij'],retained_failure=type(exc).__name__+':'+str(exc))
        cases.append(record)
        if progress:print(old['observation_id'],old['kij'],record.get('retained_failure',record.get('certificate',{}).get('status')),'visited',record.get('certificate',{}).get('visited'),file=sys.stderr,flush=True)
    checked(digest)
    certified=len(cases)==6 and all(c.get('certificate',{}).get('status')=='CERTIFIED_EPSILON_PLANE' for c in cases)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),cases=cases,global_epsilon_supporting_plane_certified=certified,empirical_validation=False,physical_uncertainty_certified=False,exact_coexistence_certified=False,control_authority='none',proof_limits=p['proof_limits'])


def audit(digest,study_sha,progress=False):
    import bounds as b
    import reference as r
    p,pr,source=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external study differs')
    report=load(raw);checks=0;errors=[];out=[]
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    fields={'version','freeze_sha256','source_contract_sha256','cases','global_epsilon_supporting_plane_certified','empirical_validation','physical_uncertainty_certified','exact_coexistence_certified','control_authority','proof_limits'}
    gate(isinstance(report,dict) and set(report)==fields,'report_shape')
    gate(report['version']==VERSION and report['freeze_sha256']==digest and report['source_contract_sha256']==sha((HERE/'source-contract.json').read_bytes()),'report_identity')
    gate(report['control_authority']=='none' and report['proof_limits']==p['proof_limits'],'authority_and_limits')
    expected={(v['observation_id'],v['kij']) for v in source};seen={(v.get('observation_id'),v.get('kij')) for v in report['cases'] if isinstance(v,dict)}
    gate(len(report['cases'])==6 and seen==expected,'complete_six_cases')
    for record in report['cases']:
        try:
            old=next(v for v in source if (v['observation_id'],v['kij'])==(record['observation_id'],record['kij']));params=b.coefficients(old['nominal_T_K'],old['total_P_Pa'],pr,old['kij']);v=r.check_case(record,params,old,p);checks+=v['checks'];errors.extend(v['errors']);out.append(dict(observation_id=old['observation_id'],kij=old['kij'],**v))
            if progress:print(old['observation_id'],old['kij'],'audit_checks',v['checks'],'errors',len(v['errors']),file=sys.stderr,flush=True)
        except (KeyError,ValueError,TypeError,ArithmeticError,StopIteration,IndexError) as exc:errors.append(type(exc).__name__+':'+str(exc))
    certified=sum(v['certified'] for v in out)
    gate(report['global_epsilon_supporting_plane_certified'] is (certified==6),'all_case_model_claim')
    for key in ['empirical_validation','physical_uncertainty_certified','exact_coexistence_certified']:gate(report[key] is False,'unsupported_claim:'+key)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,status='PASS' if not errors else 'FAIL',checks=checks,errors=errors,reference_cases=out,certified_cases=certified,empirical_validation=False,trust_boundary='Shared directed Decimal library;closed analytical derivatives plus retained interval AD of the simplified expression and alternate scalar value. Complete partition and analytic tails. Not a second interval library,formal proof or empirical validation.')


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:p.add_argument('--'+key+'-sha256')
    args=p.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={n:sha((HERE/n).read_bytes()) for n in FILES})))
    elif args.action in ('capture','audit'):
        p,_,_=checked(args.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if args.action=='capture' else 'results/first-audit-attempt.json'),dict(action=args.action,freeze_sha256=args.freeze_sha256,study_sha256=args.study_sha256))
        out=build(args.freeze_sha256,True) if args.action=='capture' else audit(args.freeze_sha256,args.study_sha256,True)
        print(exclusive(HERE/('results/study.json' if args.action=='capture' else 'results/independent.json'),out))
        if len(encoded(out))>p['maximum_report_bytes']:raise ValueError('registered report budget exceeded;first output retained')
        return int(args.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if args.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(args.study_sha256 if args.action=='replay' else args.audit_sha256):raise ValueError('first output differs')
        out=build(args.freeze_sha256) if args.action=='replay' else audit(args.freeze_sha256,args.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+args.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
