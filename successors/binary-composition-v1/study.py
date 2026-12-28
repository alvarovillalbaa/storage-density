"""Exclusive model phase-composition enclosure capture,audit and replay."""
import argparse
from fractions import Fraction as F
from pathlib import Path
import sys
from upstream import io,previous as v2,I

HERE=Path(__file__).resolve().parent;OWNER=HERE.parents[1];VERSION='en02/binary-composition/1.0.0'
PARENT_FREEZE='d5db6c00beb0347761fc06aed3591941f2d970fd25185567af2ff7b326e33343'
PARENT_STUDY='e975361c31bf945ba4b81d0aa07111eda7fe4049e816c794c2ee170fe4ce0c2e'
PARENT_AUDIT='50fe806c189373c5262adaa9a2fabd7ddf4b7273e494b2c2db3a79d284880811'
FILES=('README.md','reference.md','protocol.json','source-contract.json','deviation.json','development.json','upstream.py','localize.py','reference.py','study.py','tests/unit/test_localize.py')
sha,load,encoded,exclusive=io.sha,io.load,io.encoded,io.exclusive


def sources():
    for rel,b in load((HERE/'source-contract.json').read_bytes())['files'].items():
        q=Path(rel)
        if q.is_absolute() or '..' in q.parts or not q.parts or q.parts[0]!='successors':raise ValueError('unconfined source')
        q=(OWNER/q).resolve()
        if not q.is_relative_to(OWNER):raise ValueError('source escape')
        raw=q.read_bytes()
        if sha(raw)!=b['sha256'] or len(raw)!=b['bytes']:raise ValueError('upstream drift:'+rel)
    _,pr,old=io.checked(PARENT_FREEZE);base=HERE.parent/'binary-global-v2';raw=(base/'results/study.json').read_bytes();araw=(base/'results/independent.json').read_bytes()
    if sha(raw)!=PARENT_STUDY or sha(araw)!=PARENT_AUDIT:raise ValueError('parent result differs')
    report,audit=load(raw),load(araw)
    if audit['status']!='PASS' or audit['certified_cases']!=6 or audit['study_sha256']!=PARENT_STUDY or report['global_epsilon_supporting_plane_certified'] is not True:raise ValueError('parent global proof not admitted')
    return load((HERE/'protocol.json').read_bytes()),pr,old,report['cases']


def checked(digest):
    raw=(HERE/'freeze.json').read_bytes()
    if sha(raw)!=digest:raise ValueError('external freeze differs')
    f=load(raw)
    if f['version']!=VERSION or set(f['files'])!=set(FILES):raise ValueError('frozen closure differs')
    for name,h in f['files'].items():
        if sha((HERE/name).read_bytes())!=h:raise ValueError('frozen source drift:'+name)
    return sources()


def derived_fields(p,parent,old,cert):
    volumes=[]
    for core in cert['cores']:
        a,b,w0,w1=map(F,core['box']);x=v2.span(a,b);w=v2.span(w0,w1);covolume=p['bw']+(p['bo']-p['bw'])*x;volumes.append((covolume*(1+w.exp())).saved())
    reference=F(old['diagnostics']['decomposition']['apparent_source_like_k_Pa'])
    if reference<=0:raise ValueError('proxy reference must be positive')
    ratios=cert['theorem']['inverse_liquid_composition_proxy_ratio_exact'] if cert['status']=='CERTIFIED_MODEL_PHASE_PAIR' else None
    proxy=None if ratios is None else [str(reference*F(r)) for r in ratios]
    return dict(molar_volume_intervals_m3_mol=volumes,model_liquid_vapor_volume_ordered=F(volumes[0][1])<F(volumes[1][0]),frozen_proxy_reference_Pa=str(reference),frozen_processing_proxy_interval_Pa_exact=proxy,empirical_validation=False,physical_Henry_error_bounded=False,exact_point_values_reported=False,observed_phase_amounts_inferred=False)


def build(digest,progress=False):
    import localize
    p,pr,old,parents=checked(digest);oldmap={(v['observation_id'],v['kij']):v for v in old};cases=[]
    for parent in parents:
        identity=parent['observation_id'],parent['kij']
        try:
            source=oldmap[identity];params=v2.coefficients(source['nominal_T_K'],source['total_P_Pa'],pr,source['kij']);mu,guides,endpoints=v2.planes_and_guides(source,params)
            if [mu,guides,endpoints]!=[parent['plane_exact'],parent['guides'],parent['endpoint_gaps']]:raise ValueError('parent state mapping differs')
            cert=localize.certificate(params,parent,p);record=dict(observation_id=identity[0],kij=identity[1],certificate=cert,**derived_fields(params,parent,source,cert))
        except Exception as exc:record=dict(observation_id=identity[0],kij=identity[1],retained_failure=type(exc).__name__+':'+str(exc))
        cases.append(record)
        if progress:print(*identity,record.get('retained_failure',record.get('certificate',{}).get('status')),'cells',record.get('certificate',{}).get('considered_cells'),file=sys.stderr,flush=True)
    checked(digest)
    verified=len(cases)==6 and all(c.get('certificate',{}).get('status')=='CERTIFIED_MODEL_PHASE_PAIR' and c.get('model_liquid_vapor_volume_ordered') is True for c in cases)
    return dict(version=VERSION,freeze_sha256=digest,source_contract_sha256=sha((HERE/'source-contract.json').read_bytes()),parent_study_sha256=PARENT_STUDY,cases=cases,model_phase_pair_conditions_verified=verified,independent_physical_observations=0,empirical_validation=False,physical_Henry_error_bounded=False,exact_point_values_reported=False,control_authority='none',proof_limits=p['proof_limits'])


def audit(digest,study_sha,progress=False):
    import reference
    p,pr,old,parents=checked(digest);raw=(HERE/'results/study.json').read_bytes()
    if sha(raw)!=study_sha:raise ValueError('external study differs')
    report=load(raw);checks=0;errors=[];out=[]
    def gate(ok,label):
        nonlocal checks
        checks+=1
        if not ok:errors.append(label)
    fields={'version','freeze_sha256','source_contract_sha256','parent_study_sha256','cases','model_phase_pair_conditions_verified','independent_physical_observations','empirical_validation','physical_Henry_error_bounded','exact_point_values_reported','control_authority','proof_limits'}
    gate(isinstance(report,dict) and set(report)==fields,'report_shape')
    gate(report['version']==VERSION and report['freeze_sha256']==digest and report['parent_study_sha256']==PARENT_STUDY and report['source_contract_sha256']==sha((HERE/'source-contract.json').read_bytes()),'report_identity')
    gate(report['control_authority']=='none' and report['proof_limits']==p['proof_limits'] and report['independent_physical_observations']==0,'authority_limits_and_no_new_data')
    oldmap={(v['observation_id'],v['kij']):v for v in old};parentmap={(v['observation_id'],v['kij']):v for v in parents};seen={(v.get('observation_id'),v.get('kij')) for v in report['cases'] if isinstance(v,dict)};gate(len(report['cases'])==6 and seen==set(parentmap),'complete_six_cases')
    casefields={'observation_id','kij','certificate','molar_volume_intervals_m3_mol','model_liquid_vapor_volume_ordered','frozen_proxy_reference_Pa','frozen_processing_proxy_interval_Pa_exact','empirical_validation','physical_Henry_error_bounded','exact_point_values_reported','observed_phase_amounts_inferred'}
    for record in report['cases']:
        try:
            if not isinstance(record,dict) or set(record)!=casefields:raise ValueError('case shape differs')
            identity=record['observation_id'],record['kij'];source=oldmap[identity];parent=parentmap[identity];params=v2.coefficients(source['nominal_T_K'],source['total_P_Pa'],pr,source['kij']);r=reference.check(record['certificate'],params,parent,p);checks+=r['checks'];errors.extend(r['errors'])
            derived=derived_fields(params,parent,source,record['certificate']);gate(all(record[k]==v for k,v in derived.items()),'volume_and_frozen_proxy_readback')
            gate(all(record[k] is False for k in ['empirical_validation','physical_Henry_error_bounded','exact_point_values_reported','observed_phase_amounts_inferred']),'case_no_physical_promotion')
            if r['model_phase_pair_verified']:gate(record['model_liquid_vapor_volume_ordered'] is True,'model_density_order')
            out.append(dict(observation_id=identity[0],kij=identity[1],**r))
            if progress:print(*identity,'audit_checks',r['checks'],'errors',len(r['errors']),file=sys.stderr,flush=True)
        except (KeyError,ValueError,TypeError,ArithmeticError,IndexError) as exc:errors.append(type(exc).__name__+':'+str(exc))
    count=sum(v['model_phase_pair_verified'] for v in out);gate(report['model_phase_pair_conditions_verified'] is (count==6),'all_case_model_claim')
    for k in ['empirical_validation','physical_Henry_error_bounded','exact_point_values_reported']:gate(report[k] is False,'unsupported_claim:'+k)
    checked(digest)
    return dict(version=VERSION,freeze_sha256=digest,study_sha256=study_sha,status='PASS' if not errors else 'FAIL',checks=checks,errors=errors,reference_cases=out,verified_phase_pairs=count,inherited_leaf_claims_checked=sum(v['inherited_leaf_claims_checked'] for v in out),fresh_leaf_claims_recomputed=sum(v['fresh_leaf_claims_recomputed'] for v in out),empirical_validation=False,trust_boundary='Inherited v2 proof readback is distinct from fresh bounds. New anchored bounds have independent exact rational quadratic/coercivity checks. Phase inference uses the documented compactness,reduction,support-line and strict-convexity argument. Shared Decimal/PR implementation and derivation remain trusted;not formal or physical validation.')


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['seal','capture','audit','replay','audit-replay'])
    for key in ['freeze','study','audit']:p.add_argument('--'+key+'-sha256')
    args=p.parse_args()
    if args.action=='seal':
        if (HERE/'results').exists():raise ValueError('first claim exists')
        sources();print(exclusive(HERE/'freeze.json',dict(version=VERSION,files={name:sha((HERE/name).read_bytes()) for name in FILES})))
    elif args.action in ['capture','audit']:
        proto,*_=checked(args.freeze_sha256);exclusive(HERE/('results/first-attempt.json' if args.action=='capture' else 'results/first-audit-attempt.json'),dict(action=args.action,freeze_sha256=args.freeze_sha256,study_sha256=args.study_sha256))
        out=build(args.freeze_sha256,True) if args.action=='capture' else audit(args.freeze_sha256,args.study_sha256,True);print(exclusive(HERE/('results/study.json' if args.action=='capture' else 'results/independent.json'),out))
        if len(encoded(out))>proto['maximum_report_bytes']:raise ValueError('registered report cap exceeded;first output retained')
        return int(args.action=='audit' and out['status']!='PASS')
    else:
        raw=(HERE/('results/study.json' if args.action=='replay' else 'results/independent.json')).read_bytes()
        if sha(raw)!=(args.study_sha256 if args.action=='replay' else args.audit_sha256):raise ValueError('first output differs')
        out=build(args.freeze_sha256) if args.action=='replay' else audit(args.freeze_sha256,args.study_sha256)
        if raw!=encoded(out):raise ValueError('exact replay differs')
        print('PASS exact '+args.action+' bytes '+sha(raw))
    return 0


if __name__=='__main__':raise SystemExit(main())
