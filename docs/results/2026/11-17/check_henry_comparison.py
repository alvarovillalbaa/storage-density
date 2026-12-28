"""Immutable replay and adversarial checks for the external Henry comparison."""
import argparse
from copy import deepcopy
from decimal import Decimal as D,localcontext
import hashlib
import json
from pathlib import Path
import subprocess
import sys

OWNER=Path(__file__).resolve().parents[4]
EVIDENCE=Path(__file__).resolve().parent
STAGE=OWNER/'successors/henry-comparison-v1'
FREEZE='477c5b7489a23832ed8abdb1d7b3bdf2db5ca9a5fb87e72f185f162d037c1b45'
STUDY='f86b93bd14da286fedcc41b0635def1aef67d3dd54222106299b2ceddfa5956c'
AUDIT='0b1a4cf09eaefa9e496e633952694b2ec7b22c678a5c67d9dd39d8b66e7db0d5'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot():
    return {str(p.relative_to(STAGE)):{'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)}
            for p in sorted(STAGE.rglob('*')) if p.is_file() and '__pycache__' not in p.parts}


def write(name,obj):
    with (EVIDENCE/name).open('x') as f:json.dump(obj,f,indent=2,sort_keys=True);f.write('\n')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['replay','forgeries']);a=parser.parse_args()
    assert sha(STAGE/'freeze.json')==FREEZE and sha(STAGE/'results/study.json')==STUDY and sha(STAGE/'results/independent.json')==AUDIT
    before=snapshot()
    if a.action=='replay':
        rows=[]
        for runtime,exe in [('3.12',sys.executable),('3.11','/opt/homebrew/bin/python3.11')]:
            for action in ['replay','audit-replay']:
                cmd=[exe,'-B',str(STAGE/'study.py'),action,'--freeze-sha256',FREEZE,'--study-sha256',STUDY]
                if action=='audit-replay':cmd+=['--audit-sha256',AUDIT]
                result=subprocess.run(cmd,cwd=OWNER,capture_output=True,text=True)
                rows.append({'runtime':runtime,'action':action,'exit_code':result.returncode,'stdout':result.stdout.strip(),'stderr':result.stderr.strip()})
                assert result.returncode==0,rows[-1]
        assert snapshot()==before
        write('henry-comparison-replay.json',{'status':'PASS','checks':rows,'stage_files_preserved_hash_bytes_string_ns':before,
              'new_environments_or_dependencies':0,'source_export_or_fresh_install':False})
        print('PASS4 exact primary/audit replays;18 frozen source/first-output files unchanged')
    else:
        sys.path.insert(0,str(STAGE));import study;import audit;import reference
        card,protocol,pr=study.checked(FREEZE);report=study.load((STAGE/'results/study.json').read_bytes())
        def cached(fn):
            memo={}
            def wrapper(*args):
                key=repr(args)
                if key not in memo:memo[key]=fn(*args)
                return memo[key]
            return wrapper
        reference.limit=cached(reference.limit);reference.finite_dilution=cached(reference.finite_dilution)
        baseline=audit.check(report,card,protocol,pr);assert baseline['status']=='PASS',baseline['errors']
        variants=[]
        bad=deepcopy(report);bad['empirical_validation']=True;variants.append(('false_experimental_validation_claim',bad))
        bad=deepcopy(report);bad['units']['source_program_log']='ln(kH/1MPa)';variants.append(('GPa_to_MPa_log_convention_forged',bad))
        bad=deepcopy(report);bad['comparisons'][0]['relative_PR_minus_reference']='0';bad['comparisons'][0]['reference_screen']='WITHIN_AUTHORED_20PCT_REFERENCE_SCREEN';variants.append(('model_error_and_screen_forged',bad))
        bad=deepcopy(report);bad['states'][0]['point']['roots'].pop();variants.append(('physical_water_root_omitted',bad))
        bad=deepcopy(report);bad['comparisons'].pop();variants.append(('interaction_comparison_omitted',bad))
        bad=deepcopy(report)
        with localcontext() as ctx:
            ctx.prec=90;bad['states'][0]['pressure_Pa']=str(D(bad['states'][0]['pressure_Pa'])+D(1000000))
        variants.append(('saturation_pressure_mismatched',bad))
        rows=[]
        for name,bad in variants:
            result=audit.check(bad,card,protocol,pr);assert result['status']=='FAIL' and result['errors'],name
            rows.append({'forgery':name,'denied':True,'errors':result['errors'][:12]})
        assert snapshot()==before
        write('henry-comparison-forgeries.json',{'status':'PASS','denials':len(rows),'registered_forgeries':rows,
              'pristine_baseline_checks':baseline['checks'],'canonical_outputs_modified':False,
              'reference_cache':'Every independent trace limit and finite-dilution state computed on pristine baseline,then memoized;coverage,units,property,error,screen and proof-limit checks rerun.'})
        print('PASS6 scientific forgeries denied')


if __name__=='__main__':main()
