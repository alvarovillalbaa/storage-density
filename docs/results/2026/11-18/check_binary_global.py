"""Immutable global-bound replays, exact partition readback and forgery denials."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4]
EVIDENCE=Path(__file__).resolve().parent
STAGE=OWNER/'successors/binary-global-v1'
FREEZE='687b5fdbd5a8fa9979e62e9289a5898803c1691a2e3019a1b677b9e39ff04e65'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():return {str(p.relative_to(STAGE)):dict(sha256=sha(p),bytes=p.stat().st_size,mtime_ns=str(p.stat().st_mtime_ns)) for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['replay','forgeries','exact','fnd']);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256',required=True);args=parser.parse_args()
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==args.study_sha256 and sha(STAGE/'results/independent.json')==args.audit_sha256
    before=snapshot()
    if args.action=='replay':
        def runtime_check(pair):
            runtime,exe=pair;records=[]
            for action in ['audit-replay']:
                cmd=[exe,'-B',str(STAGE/'study.py'),action,'--freeze-sha256',FREEZE,'--study-sha256',args.study_sha256]
                if action=='audit-replay':cmd+=['--audit-sha256',args.audit_sha256]
                p=subprocess.run(cmd,cwd=OWNER,capture_output=True,text=True);records.append(dict(runtime=runtime,action=action,exit_code=p.returncode,stdout=p.stdout,stderr=p.stderr));print(runtime,action,p.returncode,flush=True)
            return records
        primary=json.loads((EVIDENCE/'binary-global-primary-replay.json').read_text());assert primary['status']=='PASS' and primary['study_sha256']==args.study_sha256
        checks=[{k:primary[k] for k in ['runtime','action','exit_code','stdout','stderr']}]+runtime_check(('3.11','/opt/homebrew/bin/python3.11'))
        preserved=snapshot()==before;ok=preserved and all(c['exit_code']==0 for c in checks)
        write('binary-global-replay.json',dict(status='PASS' if ok else 'FAIL',checks=checks,stage_files_preserved_hash_bytes_string_ns=before,preserved=preserved,new_dependencies_or_environments=0,source_export_or_fresh_install=False));assert ok
    elif args.action=='forgeries':
        sys.path.insert(0,str(STAGE));import study;import bounds as b;import reference as r
        p,pr,sources=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes());record=report['cases'][0];source=sources[0];params=b.coefficients(source['nominal_T_K'],source['total_P_Pa'],pr,source['kij'])
        baseline=r.check_case(record,params,source,p);assert not baseline['errors'],baseline
        variants=[]
        bad=deepcopy(record);bad['certificate']['leaves'].pop();variants.append(('partition_leaf_erased',bad))
        bad=deepcopy(record);bad['certificate']['leaves'][0]['lower']='1';variants.append(('accepted_lower_bound_forged',bad))
        bad=deepcopy(record);bad['certificate']['domain']=['0','1','-31','12'];variants.append(('compact_domain_shrunk',bad))
        bad=deepcopy(record);bad['certificate']['epsilon_G_over_RT']='0.1';variants.append(('tolerance_widened',bad))
        bad=deepcopy(record);bad['certificate']['tail']['low_volume_lower']=['100','100'];variants.append(('tail_bound_forged',bad))
        bad=deepcopy(record);leaf=bad['certificate']['leaves'].pop();bad['certificate']['unresolved'].append(leaf['path']);bad['certificate']['status']='CERTIFIED_EPSILON_PLANE';variants.append(('unresolved_cell_certified',bad))
        bad=deepcopy(record);bad['empirical_validation']=True;variants.append(('empirical_validation_claimed',bad))
        bad=deepcopy(record);bad['exact_coexistence_certified']=True;variants.append(('exact_coexistence_claimed',bad))
        bad=deepcopy(record);bad['candidate_global_gap_upper_G_over_RT']='-1';variants.append(('candidate_gap_bound_forged',bad))
        checks=[]
        for name,bad in variants:
            try:out=r.check_case(bad,params,source,p);errors=out['errors']
            except (KeyError,ValueError,TypeError,ArithmeticError) as exc:errors=[type(exc).__name__+':'+str(exc)]
            checks.append(dict(forgery=name,denied=bool(errors),errors=errors[:12]));print(name,'DENIED' if errors else 'ACCEPTED',flush=True)
        preserved=snapshot()==before;ok=preserved and all(c['denied'] for c in checks)
        write('binary-global-forgeries.json',dict(status='PASS' if ok else 'FAIL',denials=sum(c['denied'] for c in checks),forgeries=checks,pristine_case_checks=baseline['checks'],canonical_outputs_modified=not preserved,scope='Full first-case interval readback per mutation;complete six-case baseline is the frozen audit.'));assert ok
    elif args.action=='fnd':
        sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate
        protocol=json.loads((STAGE/'protocol.json').read_text());freeze=json.loads((STAGE/'freeze.json').read_text())
        artifact=dict(schema_version='0.1.0',artifact_id='en02-binary-global-v1',artifact_type='BinaryGlobalEpsilonSupportingPlane',project_id='EN-02',producer_version='1.0.0',payload_schema='en02/binary-global/1.0.0',payload_path='successors/binary-global-v1/results/study.json',payload_sha256=args.study_sha256,evidence_class='derived',units=dict(composition='mol/mol',volume_coordinate='dimensionless',free_energy_gap='dimensionless'),limitations=protocol['proof_limits']+['FND validates schema and raw integrity only;not interval mathematics or physical truth.'],provenance=dict(created_at=datetime.now(timezone.utc).isoformat(),producer_revision='sha256:'+freeze['files']['study.py'],source_refs=['urn:sha256:'+FREEZE,'urn:sha256:'+sha(STAGE/'source-contract.json')],parent_artifact_ids=['en02-oxygen-vle-v1']))
        errors=validate(artifact,'artifact',root=OWNER);assert not errors,errors
        write('binary-global-v1.artifact.json',artifact);checks=[]
        for field,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','9.0.0')]:
            bad=deepcopy(artifact);bad[field]=value;errors=validate(bad,'artifact',root=OWNER);checks.append(dict(field=field,denied=bool(errors),errors=errors));assert errors,field
        assert snapshot()==before
        write('binary-global-fnd.json',dict(status='PASS',envelopes=1,tamper_denials=3,records=checks,artifact_path='docs/results/2026/11-18/binary-global-v1.artifact.json',artifact_sha256=sha(EVIDENCE/'binary-global-v1.artifact.json'),runtime='existing Python3.12',base3_11_FND_executed=False,new_dependencies_or_environments=0,physics_validated_by_FND=False));print('PASS FND envelope and3 tamper denials',flush=True)
    else:
        sys.path.insert(0,str(STAGE));import bounds as b;import reference as r
        report=json.loads((STAGE/'results/study.json').read_text());audit=json.loads((STAGE/'results/independent.json').read_text());protocol=json.loads((STAGE/'protocol.json').read_text());cases=[];checks=0
        def gate(ok):
            nonlocal checks
            checks+=1;assert ok
        gate(audit['status']=='PASS');gate(len(report['cases'])==6);gate(audit['study_sha256']==args.study_sha256)
        for case in report['cases']:
            cert=case['certificate'];paths=[v['path'] for v in cert['leaves']]+cert['unresolved'];gate(r.partition(paths)==len(paths));area=F(0)
            for path in paths:
                x0,x1,w0,w1=b.box_from_path(path,protocol['domain']);gate(0<=x0<x1<=1 and F(-32)<=w0<w1<=12);area+=(x1-x0)*(w1-w0)
            gate(area==44);certified=cert['status']=='CERTIFIED_EPSILON_PLANE'
            gate(not certified or not cert['unresolved']);gate(not certified or cert['visited']==2*len(paths)-1)
            if certified:
                gate(all(min(F(leaf['lower']),F(leaf['alternate_lower']))>=-F(protocol['epsilon_G_over_RT']) for leaf in cert['leaves']))
                gate(all(F(cert['tail'][k][0])>=0 for k in ['low_volume_lower','high_volume_lower','high_tail_derivative_lower']))
                gate(F(case['candidate_global_gap_upper_G_over_RT'])>=F(protocol['epsilon_G_over_RT'])+max(F(v['plane_gap_G_over_RT'][1]) for v in case['endpoint_gaps']))
            else:gate(case['candidate_global_gap_upper_G_over_RT'] is None)
            gate(case['empirical_validation'] is False and case['exact_coexistence_certified'] is False)
            cases.append(dict(observation_id=case['observation_id'],kij=case['kij'],status=cert['status'],accepted_leaves=len(cert['leaves']),unresolved_cells=len(cert['unresolved']),visited_cells=cert['visited'],compact_area_exact=str(area),maximum_depth=max(map(len,paths)),minimum_leaf_lower_exact=str(min(min(F(v['lower']),F(v['alternate_lower'])) for v in cert['leaves'])) if cert['leaves'] else None,candidate_gap_upper=case['candidate_global_gap_upper_G_over_RT']))
        gate(snapshot()==before)
        write('binary-global-exact-readback.json',dict(status='PASS',exact_rational_predicates=checks,cases=cases,scope='Exact dyadic partition area/coverage and saved rational bounds;frozen audit separately recalculates interval bounds. No new physical observation.'));print('PASS',checks,'exact predicates',flush=True)


if __name__=='__main__':main()
