"""Pinned model composition proof readback,negative controls and integrity."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[4];EVIDENCE=Path(__file__).resolve().parent;STAGE=OWNER/'successors/binary-composition-v1'
FREEZE='bd0300b8bb840d9653bae509177501c55e8816d2b9bac23e440f20800c409afe'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():return {str(p.relative_to(STAGE)):dict(sha256=sha(p),bytes=p.stat().st_size,mtime_ns=str(p.stat().st_mtime_ns)) for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}
def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['forgeries','exact','fnd']);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256',required=True);args=parser.parse_args()
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==args.study_sha256 and sha(STAGE/'results/independent.json')==args.audit_sha256
    before=snapshot();sys.path.insert(0,str(STAGE));import study;import localize as l;import reference as ref
    protocol,pr,old,parents=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes())
    if args.action=='forgeries':
        source=old[0];parent=parents[0];p=l.v2.coefficients(source['nominal_T_K'],source['total_P_Pa'],pr,source['kij']);original=report['cases'][0]['certificate'];baseline=ref.check(original,p,parent,protocol);assert baseline['model_phase_pair_verified'] and not baseline['errors']
        variants=[]
        bad=deepcopy(original);bad['leaves'].pop();variants.append(('leaf_erased',bad))
        bad=deepcopy(original);next(v for v in bad['leaves'] if v['kind']=='inherited')['primary_lower']='100';variants.append(('inherited_bound_forged',bad))
        bad=deepcopy(original);next(v for v in bad['leaves'] if v['kind']=='excluded')['primary_lower']='100';variants.append(('fresh_bound_forged',bad))
        bad=deepcopy(original);bad['core_proofs'][0][0]['curvature']['m_lower'][0]='1000000';variants.append(('core_curvature_forged',bad))
        bad=deepcopy(original);bad['cores'][0]['box'][0]='0';variants.append(('core_geometry_widened',bad))
        bad=deepcopy(original);bad['theorem']['global_plane_lower_exact']='1';variants.append(('global_lower_forged',bad))
        bad=deepcopy(original);bad['theorem']['inverse_liquid_composition_proxy_ratio_exact']=['1','1'];variants.append(('proxy_interval_shrunk',bad))
        bad=deepcopy(original);bad['theorem']['physical_Henry_error_bounded']=True;variants.append(('physical_Henry_promoted',bad))
        bad=deepcopy(original);bad['theorem']['support_line_upper_exact']='1e-99';variants.append(('support_line_bound_forged',bad))
        bad=deepcopy(original);next(v for v in bad['leaves'] if v['kind']=='excluded')['kind']='inherited';variants.append(('fresh_claim_relabelled_inherited',bad))
        bad=deepcopy(original);v=bad['leaves'].pop();bad['unresolved'].append({k:v[k] for k in ['parent','tile','path']});variants.append(('incomplete_pair_promotion',bad))
        checks=[]
        for name,bad in variants:
            result=ref.check(bad,p,parent,protocol);denied=bool(result['errors']) and result['model_phase_pair_verified'] is False;checks.append(dict(forgery=name,denied=denied,structured_errors=result['errors']));print(name,'DENIED' if denied else 'ACCEPTED',flush=True)
        ok=all(c['denied'] for c in checks) and snapshot()==before;write('binary-composition-forgeries.json',dict(status='PASS' if ok else 'FAIL',negative_payloads=len(checks),pristine_first_case_checks=baseline['checks'],checks=checks,all_refusals_structured=True,canonical_outputs_modified=snapshot()!=before));assert ok
    elif args.action=='fnd':
        sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));from research_contracts import validate
        freeze=json.loads((STAGE/'freeze.json').read_text())
        artifact=dict(schema_version='0.1.0',artifact_id='en02-binary-composition-v1',artifact_type='BinaryModelPhaseCompositionEnclosure',project_id='EN-02',producer_version='1.0.0',payload_schema='en02/binary-composition/1.0.0',payload_path='successors/binary-composition-v1/results/study.json',payload_sha256=args.study_sha256,evidence_class='derived',units=dict(composition='mol/mol',phase_mole_weight='mol/mol',molar_volume='m3/mol',frozen_processing_proxy='Pa',Gibbs_over_RT='dimensionless'),limitations=protocol['proof_limits']+['FND checks structure and raw integrity only,not the mathematical derivation or physical truth.'],provenance=dict(created_at=datetime.now(timezone.utc).isoformat(),producer_revision='sha256:'+freeze['files']['study.py'],source_refs=['urn:sha256:'+FREEZE,'urn:sha256:'+sha(STAGE/'source-contract.json')],parent_artifact_ids=['en02-binary-global-v2']))
        errors=validate(artifact,'artifact',root=OWNER);assert not errors,errors;write('binary-composition-v1.artifact.json',artifact);checks=[]
        for key,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('schema_version','9.0.0')]:
            bad=deepcopy(artifact);bad[key]=value;errors=validate(bad,'artifact',root=OWNER);assert errors,key;checks.append(dict(field=key,denied=True,errors=errors))
        assert snapshot()==before;write('binary-composition-fnd.json',dict(status='PASS',envelopes=1,tamper_denials=3,checks=checks,artifact_path='docs/results/2026/11-18/binary-composition-v1.artifact.json',artifact_sha256=sha(EVIDENCE/'binary-composition-v1.artifact.json'),runtime='existing Python3.12 only',base3_11_FND_executed=False,new_dependencies_or_environments=0,physics_validated_by_FND=False));print('PASS FND envelope and3 tamper refusals',flush=True)
    else:
        parents={(v['observation_id'],v['kij']):v for v in parents};checks=0;cases=[]
        def gate(ok):
            nonlocal checks
            checks+=1;assert ok
        gate(len(report['cases'])==6);gate(report['model_phase_pair_conditions_verified'] is True)
        for case in report['cases']:
            c=case['certificate'];parent=parents[case['observation_id'],case['kij']];cores=l.geometry(parent,protocol);gate(cores==c['cores']);seed=l.roots(parent,cores,protocol['domain']);groups={key:[] for key in seed};area=F(0)
            for leaf in c['leaves']:
                key=leaf['parent'],leaf['tile'];gate(key in seed);groups[key].append(leaf['path']);box=l.v2.box_from_path(leaf['path'],seed[key]);gate(0<=box[0]<box[1]<=1 and F(-32)<=box[2]<box[3]<=12);area+=(box[1]-box[0])*(box[3]-box[2])
                if leaf['kind']!='core':gate(min(F(leaf['primary_lower']),F(leaf['reference_lower']))>=F(protocol['exterior_threshold']))
            gate(area==44);gate(all(ref.partition(paths)==len(paths) for paths in groups.values()));gate(not c['unresolved'] and c['witness'] is None);gate(c['considered_cells']==2*len(c['leaves'])-len(seed))
            t=c['theorem'];a,b=map(F,t['liquid_O2_interval_exact']);v0,v1=map(F,t['vapor_O2_interval_exact']);z=F(t['bulk_composition_exact']);alpha,beta=map(F,t['vapor_mole_weight_interval_exact']);q=F(cores[0]['anchor'][0]);ratio=list(map(F,t['inverse_liquid_composition_proxy_ratio_exact']))
            gate(a<b<z<v0<v1);gate(alpha*(v1-b)==z-b and beta*(v0-a)==z-a);gate(ratio[0]*b==q and ratio[1]*a==q);gate(ratio[0]>=1/F('1.001') and ratio[1]<=1/F('.999'))
            K=F(case['frozen_proxy_reference_Pa']);proxy=list(map(F,case['frozen_processing_proxy_interval_Pa_exact']));gate(proxy[0]*b==K*q and proxy[1]*a==K*q)
            for core in cores:
                center=F(core['anchor'][0]);lo,hi=map(F,core['box'][:2]);gate(center*F('.999')<=lo<center<hi<=center*F('1.001'))
            gate(F(t['support_line_upper_exact'])<F(protocol['exterior_threshold']));gate(t['model_phase_pair_unique'] is True and t['physical_Henry_error_bounded'] is False and case['empirical_validation'] is False);gate(case['model_liquid_vapor_volume_ordered'] is True)
            cases.append(dict(observation_id=case['observation_id'],kij=case['kij'],considered_cells=c['considered_cells'],terminal_leaves=len(c['leaves']),compact_area_exact=str(area),inherited_exclusions=c['inherited_exclusions'],fresh_exterior_evaluations=c['fresh_exterior_evaluations'],liquid_O2_interval_exact=t['liquid_O2_interval_exact'],vapor_O2_interval_exact=t['vapor_O2_interval_exact'],vapor_mole_weight_interval_exact=t['vapor_mole_weight_interval_exact'],inverse_proxy_ratio_exact=t['inverse_liquid_composition_proxy_ratio_exact']))
        gate(snapshot()==before);write('binary-composition-exact-readback.json',dict(status='PASS',exact_rational_predicates=checks,cases=cases,scope='Exact forest coverage,lever and fixed-numerator proxy identities. Full fresh/inherited/theorem audit is separate. No empirical uncertainty or observed phase amount.'));print('PASS',checks,'exact predicates',flush=True)


if __name__=='__main__':main()
