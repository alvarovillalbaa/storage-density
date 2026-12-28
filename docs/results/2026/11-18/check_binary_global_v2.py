"""Pinned replay, exact coverage readback and report-forgery controls."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4];EVIDENCE=Path(__file__).resolve().parent;STAGE=OWNER/'successors/binary-global-v2'
FREEZE='d5db6c00beb0347761fc06aed3591941f2d970fd25185567af2ff7b326e33343'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():return {str(p.relative_to(STAGE)):dict(sha256=sha(p),bytes=p.stat().st_size,mtime_ns=str(p.stat().st_mtime_ns)) for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['replay','forgeries','exact','fnd']);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256',required=True);args=parser.parse_args()
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==args.study_sha256 and sha(STAGE/'results/independent.json')==args.audit_sha256
    before=snapshot()
    if args.action=='replay':
        def check(action):
            command=['/opt/homebrew/bin/python3.11','-B',str(STAGE/'study.py'),action,'--freeze-sha256',FREEZE,'--study-sha256',args.study_sha256]
            if action=='audit-replay':command+=['--audit-sha256',args.audit_sha256]
            p=subprocess.run(command,cwd=OWNER,capture_output=True,text=True);print(action,p.returncode,flush=True);return dict(runtime='3.11.16',action=action,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr)
        with ThreadPoolExecutor(max_workers=2) as pool:checks=list(pool.map(check,['replay','audit-replay']))
        ok=all(v['exit_code']==0 for v in checks) and snapshot()==before
        write('binary-global-v2-replay.json',dict(status='PASS' if ok else 'FAIL',checks=checks,original_runtime='3.12.14',exact_primary_and_audit_replays=2,stage_files_preserved_hash_bytes_string_ns=before,new_dependencies_or_environments=0,source_export_or_fresh_install=False));assert ok
    elif args.action=='forgeries':
        sys.path.insert(0,str(STAGE));import study;import bounds as b;import reference as r
        protocol,pr,sources=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes());source=sources[0];original=report['cases'][0];p=b.coefficients(source['nominal_T_K'],source['total_P_Pa'],pr,source['kij'])
        baseline=r.check_case(original,p,source,protocol);assert not baseline['errors'],baseline
        variants=[]
        bad=deepcopy(original);bad['certificate']['leaves'].pop();variants.append(('leaf_erased',bad))
        bad=deepcopy(original);bad['certificate']['leaves'][0]['lower']='1';variants.append(('numerical_bound_forged',bad))
        bad=deepcopy(original);bad['certificate']['leaves'][0]['faces']='0U1L-forged';variants.append(('monotone_face_trace_forged',bad))
        bad=deepcopy(original);bad['certificate']['domain']=['0','1','-31','12'];variants.append(('domain_shrunk',bad))
        bad=deepcopy(original);bad['certificate']['epsilon_G_over_RT']='0.1';variants.append(('tolerance_widened',bad))
        bad=deepcopy(original);bad['certificate']['tail']['low_volume_lower']=['100','100'];variants.append(('tail_forged',bad))
        bad=deepcopy(original);leaf=bad['certificate']['leaves'].pop();bad['certificate']['unresolved'].append(leaf['path']);bad['certificate']['status']='CERTIFIED_EPSILON_PLANE';bad['candidate_global_gap_upper_G_over_RT']=None;variants.append(('incomplete_certificate_with_null_gap',bad))
        bad=deepcopy(original);bad['empirical_validation']=True;variants.append(('empirical_validation_promoted',bad))
        bad=deepcopy(original);bad['exact_coexistence_certified']=True;variants.append(('exact_coexistence_promoted',bad))
        bad=deepcopy(original);bad['candidate_global_gap_upper_G_over_RT']='-1';variants.append(('candidate_gap_forged',bad))
        bad=deepcopy(original);bad['source_original_reduction_reproduced']=True;variants.append(('unregistered_claim_injected',bad))
        checks=[]
        for label,record in variants:
            out=r.check_case(record,p,source,protocol);denied=bool(out['errors']) and out['certified'] is False;checks.append(dict(forgery=label,denied=denied,structured_errors=out['errors']));print(label,'DENIED' if denied else 'ACCEPTED',flush=True)
        ok=all(v['denied'] for v in checks) and snapshot()==before
        write('binary-global-v2-forgeries.json',dict(status='PASS' if ok else 'FAIL',negative_payloads=len(checks),pristine_first_case_checks=baseline['checks'],pristine_first_case_certified=baseline['certified'],checks=checks,all_refusals_structured=True,canonical_outputs_modified=snapshot()!=before));assert ok
    elif args.action=='fnd':
        sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate
        protocol=json.loads((STAGE/'protocol.json').read_text());freeze=json.loads((STAGE/'freeze.json').read_text())
        artifact=dict(schema_version='0.1.0',artifact_id='en02-binary-global-v2',artifact_type='BinaryGlobalEpsilonSupportingPlane',project_id='EN-02',producer_version='2.0.0',payload_schema='en02/binary-global/2.0.0',payload_path='successors/binary-global-v2/results/study.json',payload_sha256=args.study_sha256,evidence_class='derived',units=dict(composition='mol/mol',volume_coordinate='dimensionless',free_energy_gap='dimensionless'),limitations=protocol['proof_limits']+['FND validates structure and raw integrity only,not interval mathematics or physical truth.'],provenance=dict(created_at=datetime.now(timezone.utc).isoformat(),producer_revision='sha256:'+freeze['files']['study.py'],source_refs=['urn:sha256:'+FREEZE,'urn:sha256:'+sha(STAGE/'source-contract.json')],parent_artifact_ids=['en02-binary-global-v1']))
        errors=validate(artifact,'artifact',root=OWNER);assert not errors,errors;write('binary-global-v2.artifact.json',artifact);checks=[]
        for field,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','9.0.0')]:
            bad=deepcopy(artifact);bad[field]=value;errors=validate(bad,'artifact',root=OWNER);assert errors,field;checks.append(dict(field=field,denied=True,errors=errors))
        assert snapshot()==before;write('binary-global-v2-fnd.json',dict(status='PASS',envelopes=1,tamper_denials=3,checks=checks,artifact_path='docs/results/2026/11-18/binary-global-v2.artifact.json',artifact_sha256=sha(EVIDENCE/'binary-global-v2.artifact.json'),runtime='existing Python3.12 only',base3_11_FND_executed=False,new_dependencies_or_environments=0,physics_validated_by_FND=False));print('PASS FND envelope and3 tamper refusals',flush=True)
    else:
        sys.path.insert(0,str(STAGE));import bounds as b;import reference as r
        report=json.loads((STAGE/'results/study.json').read_text());audit=json.loads((STAGE/'results/independent.json').read_text());protocol=json.loads((STAGE/'protocol.json').read_text());checks=0;cases=[]
        def gate(ok):
            nonlocal checks
            checks+=1;assert ok
        gate(audit['status']=='PASS');gate(audit['study_sha256']==args.study_sha256);gate(len(report['cases'])==6)
        for case in report['cases']:
            c=case['certificate'];paths=[v['path'] for v in c['leaves']]+c['unresolved'];gate(r.partition(paths)==len(paths));area=F(0);pending_area=F(0)
            for path in paths:
                x0,x1,w0,w1=b.box_from_path(path,protocol['domain']);gate(0<=x0<x1<=1 and F(-32)<=w0<w1<=12);area+=(x1-x0)*(w1-w0)
                if path in c['unresolved']:pending_area+=(x1-x0)*(w1-w0)
            gate(area==44);certified=c['status']=='CERTIFIED_EPSILON_PLANE'
            if certified:
                gate(not c['unresolved'] and c['witness'] is None);gate(c['visited']==2*len(c['leaves'])-1);gate(all(min(F(v['lower']),F(v['alternate_lower']))>=-F(protocol['epsilon_G_over_RT']) for v in c['leaves']))
                gate(all(F(c['tail'][k][0])>=0 for k in ['low_volume_lower','high_volume_lower','high_tail_derivative_lower']));gate(F(case['candidate_global_gap_upper_G_over_RT'])>=F(protocol['epsilon_G_over_RT'])+max(F(v['plane_gap_G_over_RT'][1]) for v in case['endpoint_gaps']))
            else:gate(case['candidate_global_gap_upper_G_over_RT'] is None)
            gate(case['empirical_validation'] is False and case['exact_coexistence_certified'] is False)
            cases.append(dict(observation_id=case['observation_id'],kij=case['kij'],status=c['status'],visited_cells=c['visited'],accepted_leaves=len(c['leaves']),unresolved_cells=len(c['unresolved']),maximum_depth=max(map(len,paths)),compact_area_exact=str(area),pending_area_exact=str(pending_area),minimum_leaf_lower_exact=str(min(min(F(v['lower']),F(v['alternate_lower'])) for v in c['leaves'])) if c['leaves'] else None,candidate_global_gap_upper=case['candidate_global_gap_upper_G_over_RT']))
        gate(snapshot()==before);write('binary-global-v2-exact-readback.json',dict(status='PASS',exact_rational_predicates=checks,cases=cases,scope='Exact dyadic coverage,resources,saved lower bounds and candidate-gap arithmetic;the frozen audit separately recomputes both interval channels. No new physical observation.'));print('PASS',checks,'exact predicates',flush=True)


if __name__=='__main__':main()
