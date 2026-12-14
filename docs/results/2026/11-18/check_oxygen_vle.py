"""Immutable VLE replay,scientific forgery refusals and exact raw readback."""
import argparse
from copy import deepcopy
from decimal import Decimal as D
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4];EVIDENCE=Path(__file__).resolve().parent;STAGE=OWNER/'successors/oxygen-vle-v1'
FREEZE='2f8bf6dc8b21a73e539afd24362d86e3c31e8de67fb17e47376b882d17d8247b'
STUDY='7fbdb5728feb479068c04c3986a62d906145f6202b7f4ac754e0ce36895814c1'
AUDIT='fa9967e89eb0dad6d88c79ebb0b80b9090261744fa6539e2a77a4243a576d4ed'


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
        for runtime,exe in [('3.12',sys.executable),('3.11','/opt/homebrew/bin/python3.11')]:
            for action in ['replay','audit-replay']:
                cmd=[exe,'-B',str(STAGE/'study.py'),action,'--freeze-sha256',FREEZE,'--study-sha256',STUDY]
                if action=='audit-replay':cmd+=['--audit-sha256',AUDIT]
                r=subprocess.run(cmd,cwd=OWNER,text=True,capture_output=True);checks.append(dict(runtime=runtime,action=action,exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr));assert r.returncode==0,checks[-1]
        assert snapshot()==before
        write('oxygen-vle-replay.json',dict(status='PASS',checks=checks,stage_files_preserved_hash_bytes_string_ns=before,new_dependencies_or_environments=0,source_export_or_fresh_install=False));print('PASS4 exact replays;15 stage files preserved')
    elif a.action=='forgeries':
        sys.path.insert(0,str(STAGE));import study;import audit
        p,pr,iapws,rows=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes())
        baseline=audit.check(report,p,pr,iapws,rows);assert baseline['status']=='PASS',baseline['errors']
        variants=[]
        bad=deepcopy(report);bad['cases'][0]['solution']['liquid_O2_fraction']='0.02';variants.append(('liquid_composition_forged',bad))
        bad=deepcopy(report);bad['cases'][0]['diagnostics']['decomposition']['log_pure_over_mixture_vapor_factor']='0';variants.append(('mixed_vapor_correction_erased',bad))
        bad=deepcopy(report);bad['cases'][0]['diagnostics']['decomposition']['apparent_source_like_k_Pa']='1';variants.append(('apparent_Henry_value_forged',bad))
        bad=deepcopy(report);bad['cases'][0]['diagnostics']['constructed_parcel']['bulk_amounts_exact'][0]='1/100';variants.append(('hydrogen_injected',bad))
        bad=deepcopy(report);bad['cases'].pop();variants.append(('coexistence_case_omitted',bad))
        bad=deepcopy(report);bad['source_original_reduction_reproduced']=True;variants.append(('original_source_reproduction_claimed',bad))
        bad=deepcopy(report);bad['global_phase_equilibrium_certified']=True;variants.append(('global_phase_certificate_claimed',bad))
        checks=[]
        for name,bad in variants:
            out=audit.check(bad,p,pr,iapws,rows);assert out['status']=='FAIL' and out['errors'],name;checks.append(dict(forgery=name,denied=True,errors=out['errors'][:12]))
        assert snapshot()==before
        write('oxygen-vle-forgeries.json',dict(status='PASS',denials=len(checks),registered_forgeries=checks,pristine_baseline_checks=baseline['checks'],all_independent_nonlinear_solves_rerun=True,canonical_outputs_modified=False));print('PASS7 scientific forgeries denied')
    else:
        report=json.loads((STAGE/'results/study.json').read_text());source=json.loads((STAGE.parent/'oxygen-observation-v1/results/study.json').read_text());rows={r['id']:r for r in source['observation_admission']};predicates=0
        def check(ok):
            nonlocal predicates
            predicates+=1;assert ok
        def interval(x):
            q=F(x);half=F(10)**D(x).as_tuple().exponent/2;return q-half,q+half
        def overlap(a,b):return max(a[0],b[0])<=min(a[1],b[1])
        check(len(report['cases'])==6)
        for case in report['cases']:
            sol=case['solution'];x,y=map(F,[sol['liquid_O2_fraction'],sol['vapor_O2_fraction']]);parcel=case['diagnostics']['constructed_parcel'];beta=F(parcel['vapor_fraction_exact']);L=list(map(F,parcel['liquid_amounts_exact']));V=list(map(F,parcel['vapor_amounts_exact']));z=list(map(F,parcel['bulk_amounts_exact']))
            check(beta==F(1,2));check(sum(L)==1-beta);check(sum(V)==beta);check(sum(z)==1)
            for i in range(3):check(L[i]+V[i]==z[i])
            check(L[1]==(1-beta)*x);check(V[1]==beta*y);check(L[0]==V[0]==z[0]==0)
            for phase,q in [('liquid',x),('vapor',y)]:
                value=sol[phase];root=value['point']['roots'][value['index']];comp=list(map(F,value['point']['composition_exact']))
                check(comp==[F(0),q,1-q]);check(root['ln_phi']==value['ln_phi']);check(root['Z']==value['Z']);check(root['mechanically_stable'] is True)
            d=case['diagnostics']['decomposition'];keys=['log_finite_concentration_factor','log_pure_over_mixture_vapor_factor','log_Dalton_over_equilibrium_y_factor','factorization_log_residual'];terms=[interval(d[k]) for k in keys]
            check(overlap((sum(v[0] for v in terms),sum(v[1] for v in terms)),interval(d['log_apparent_over_infinite'])))
            check(abs(F(d['factorization_log_residual']))<F('1e-45'))
            lo,hi=interval(d['apparent_source_like_k_Pa']);ref=F(rows[case['observation_id']]['reported_k_Pa_exact']);check(overlap((lo/ref-1,hi/ref-1),interval(case['nominal_apparent_minus_reported_relative'])))
            check(case['diagnostics']['global_phase_equilibrium_certified'] is False and d['source_original_reduction_reproduced'] is False)
        assert snapshot()==before
        write('oxygen-vle-exact-readback.json',dict(status='PASS',cases=6,exact_rational_predicates=predicates,constructed_parcels=6,source_phase_amounts_inferred=False,scope='Exact serialized composition/species identities and selected-root duplication;factor/mean-ratio consistency at serialized decimal resolution including saved numerical closure residual.Not an empirical/global-phase certificate.'));print('PASS',predicates,'exact raw readback predicates')


if __name__=='__main__':main()
