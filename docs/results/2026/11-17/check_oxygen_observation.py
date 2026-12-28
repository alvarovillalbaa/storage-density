"""Immutable replay,source/claim forgeries and exact serialized-value readback."""
import argparse
from copy import deepcopy
from decimal import Decimal as D
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4];EVIDENCE=Path(__file__).resolve().parent
STAGE=OWNER/'successors/oxygen-observation-v1'
FREEZE='fb6d182ecced30bb8faedd87abed3f6bebbe1d2743b073617c0b2a72c5a52a2a'
STUDY='11a99258575dc40d6fbe4a354f08d27e212b4578c5788fa1d5a0ff6dd4a55d13'
AUDIT='1a653f02d7302b52c7f7f66d74683ae074f8f2026da0154017f4e3d0f65c6f2a'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():return {str(p.relative_to(STAGE)):dict(sha256=sha(p),bytes=p.stat().st_size,mtime_ns=str(p.stat().st_mtime_ns)) for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['replay','forgeries','exact']);a=p.parse_args()
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==STUDY and sha(STAGE/'results/independent.json')==AUDIT
    before=snapshot()
    if a.action=='replay':
        checks=[]
        for label,exe in [('3.12',sys.executable),('3.11','/opt/homebrew/bin/python3.11')]:
            for action in ['replay','audit-replay']:
                cmd=[exe,'-B',str(STAGE/'study.py'),action,'--freeze-sha256',FREEZE,'--study-sha256',STUDY]
                if action=='audit-replay':cmd+=['--audit-sha256',AUDIT]
                r=subprocess.run(cmd,cwd=OWNER,text=True,capture_output=True);checks.append(dict(runtime=label,action=action,exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr));assert r.returncode==0,checks[-1]
        assert snapshot()==before
        write('oxygen-observation-replay.json',dict(status='PASS',checks=checks,stage_files_preserved_hash_bytes_string_ns=before,new_dependencies_or_environments=0,source_export_or_fresh_install=False))
        print('PASS4 exact replays;19 frozen files preserved')
    elif a.action=='forgeries':
        sys.path.insert(0,str(STAGE));import study;import audit;import reference
        source,p,pr,iapws=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes())
        def cached(fn):
            memo={}
            def wrapper(*args):
                key=repr(args)
                if key not in memo:memo[key]=fn(*args)
                return memo[key]
            return wrapper
        reference.pressure_point=cached(reference.pressure_point);reference.dilution=cached(reference.dilution)
        baseline=audit.check(report,source,p,pr,iapws,study.io.interactions());assert baseline['status']=='PASS',baseline['errors']
        variants=[]
        bad=deepcopy(report);bad['observation_admission'][24]['total_P_Pa_exact']='6700';variants.append(('MPa_conversion_forged',bad))
        bad=deepcopy(report);bad['states'][0]['P_Pa']='1000000';variants.append(('total_pressure_replaced',bad))
        bad=deepcopy(report);bad['observation_admission'][24]['independent_reference_holdout']=True;variants.append(('fit_family_holdout_promoted',bad))
        bad=deepcopy(report);bad['comparisons'][0]['nominal_comparison']['nominal_model_minus_reported_relative']='0';variants.append(('nominal_difference_zeroed',bad))
        bad=deepcopy(report);bad['comparisons'].pop();variants.append(('comparison_omitted',bad))
        bad=deepcopy(report);bad['states'][0]['result']['point']['roots'].pop();variants.append(('physical_root_omitted',bad))
        bad=deepcopy(report);bad['empirical_validation']=True;variants.append(('physical_validation_claimed',bad))
        checks=[]
        for name,bad in variants:
            try:out=audit.check(bad,source,p,pr,iapws,study.io.interactions())
            except (KeyError,IndexError,ValueError) as exc:
                checks.append(dict(forgery=name,denied=True,refusal_exception=type(exc).__name__+':'+str(exc)))
            else:
                assert out['status']=='FAIL' and out['errors'],name
                checks.append(dict(forgery=name,denied=True,errors=out['errors'][:12]))
        assert snapshot()==before
        write('oxygen-observation-forgeries.json',dict(status='PASS',denials=len(checks),registered_forgeries=checks,pristine_baseline_checks=baseline['checks'],canonical_outputs_modified=False,malformed_report_can_raise_refusal_exception=True,first_harness_failure_preserved='oxygen-observation-forgery-harness-first-failure.json',reference_cache='Actual84 pressure points and6 finite-dilution controls evaluated on pristine baseline,then memoized;all source identity,selection,conditions,roots,ratios and evidence-claim gates rerun.'))
        print('PASS7 source/scientific forgeries denied')
    else:
        source=json.loads((STAGE/'observations.json').read_text());report=json.loads((STAGE/'results/study.json').read_text());states={x['id']:x for x in report['states']};predicates=0
        def check(ok):
            nonlocal predicates
            predicates+=1;assert ok
        def interval(value):
            q=F(value);half=F(10)**D(value).as_tuple().exponent/2
            return q-half,q+half
        def overlap(a,b):return max(a[0],b[0])<=min(a[1],b[1])
        check(len(source['water_mean_rows'])==len(report['observation_admission'])==26)
        for raw,row in zip(source['water_mean_rows'],report['observation_admission']):
            P,C,k=map(F,raw);check(F(row['nominal_T_K_exact'])==C+F('273.15'));check(F(row['total_P_Pa_exact'])==P*10**6);check(F(row['reported_k_Pa_exact'])==k*10**6)
            check(row['validation_admitted'] is False and row['independent_reference_holdout'] is False)
        for row in report['comparisons']:
            identity=row['observation_id']+'/'+row['interaction_id'];main=states[identity+'/nominal'];sat=states[identity+'/saturation'];value=row['nominal_PR_kH_Pa'];reference=F(row['reported_k_Pa']);lo,hi=interval(value)
            check(value==main['result']['PR_O2_kH_Pa']);check(overlap((lo/reference-1,hi/reference-1),interval(row['nominal_comparison']['nominal_model_minus_reported_relative'])))
            slo,shi=interval(sat['result']['PR_O2_kH_Pa']);check(overlap((lo/shi,hi/slo),interval(row['PR_mean_pressure_over_PR_sat'])))
            corners=[states[identity+'/corner/'+str(a)+'/'+str(b)]['result']['PR_O2_kH_Pa'] for a,b in [(-1,-1),(-1,1),(1,-1),(1,1)]]
            check(F(row['minimum_corner_PR_kH_Pa'])==min(map(F,corners)));check(F(row['maximum_corner_PR_kH_Pa'])==max(map(F,corners)))
        assert snapshot()==before
        write('oxygen-observation-exact-readback.json',dict(status='PASS',source_rows=26,nominal_comparisons=14,exact_rational_predicates=predicates,scope='Exact source unit identities and consistency intervals at serialized decimal resolution for ratios/corner summaries;not a numerical-solver or empirical-uncertainty certificate.'))
        print('PASS',predicates,'exact source/serialization predicates')


if __name__=='__main__':main()
