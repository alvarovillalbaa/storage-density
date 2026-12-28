"""Byte-preserving dual-version replay and adversarial audit checks."""
import argparse
from copy import deepcopy
from fractions import Fraction as F
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

OWNER = Path(__file__).resolve().parents[4]
EVIDENCE = Path(__file__).resolve().parent
VERSIONS = {
    'phase-equilibrium-v1': {
        'freeze': 'ca8adfad38c56a8df57415d90a63bf5221a5ec2fc9fdd0bd6a3cfd2c45fbc591',
        'study': '1bfca30c8d5d0191341e07289d678a2e1123d15757d285a042f510a680abfe4f',
        'audit': '2a09e98bf0834ebbaeeadca788792cc1f6d6acf507aa6e9fbfb85cfc3ee60ef3'},
    'phase-equilibrium-v1.0.1': {
        'freeze': 'fb75282e187177501ffe7920ec72e00e6bda9177de2717d7323357b4eba09807',
        'study': '713fc4a04bdf25b0531bb665ce082349e180772a46d371951456d494831ba37c'}}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def snapshot():
    return {str(p.relative_to(OWNER)): {'sha256':sha(p),'bytes':p.stat().st_size,'mtime_ns':str(p.stat().st_mtime_ns)}
            for version in VERSIONS for p in sorted((OWNER/'successors'/version).rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def exclusive(name, obj):
    with (EVIDENCE/name).open('x') as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write('\n')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['replay','forgeries'])
    p.add_argument('--corrected-audit-sha256',required=True)
    args=p.parse_args()
    VERSIONS['phase-equilibrium-v1.0.1']['audit']=args.corrected_audit_sha256
    before=snapshot()
    for version, hashes in VERSIONS.items():
        stage=OWNER/'successors'/version
        for key,rel in [('freeze','freeze.json'),('study','results/study.json'),('audit','results/independent.json')]:
            assert sha(stage/rel)==hashes[key]
    if args.action=='replay':
        rows=[]
        for runtime,exe in [('3.12',sys.executable),('3.11','/opt/homebrew/bin/python3.11')]:
            for version,hashes in VERSIONS.items():
                for action in ['replay','audit-replay']:
                    cmd=[exe,'-B',str(OWNER/'successors'/version/'study.py'),action,
                         '--freeze-sha256',hashes['freeze'],'--study-sha256',hashes['study']]
                    if action=='audit-replay':cmd+=['--audit-sha256',hashes['audit']]
                    result=subprocess.run(cmd,cwd=OWNER,capture_output=True,text=True)
                    rows.append({'runtime':runtime,'version':version,'action':action,'exit_code':result.returncode,
                                 'stdout':result.stdout.strip(),'stderr':result.stderr.strip()})
                    assert result.returncode==0,rows[-1]
        assert snapshot()==before
        exclusive('phase-equilibrium-replay.json',{'status':'PASS','checks':rows,'stage_files_preserved_hash_bytes_string_ns':before,
                  'original_v1_scientific_audit_status':'FAIL;seven retained seed failures remain',
                  'new_environments_or_dependencies':0,'source_export_or_fresh_install':False})
        print('PASS8 exact replays;31 frozen source/first-output files unchanged')
    else:
        stage=OWNER/'successors/phase-equilibrium-v1.0.1'
        sys.path.insert(0,str(stage))
        import study
        import audit
        import helmholtz_minimum as hm
        card,protocol,prior=study.checked(VERSIONS[stage.name]['freeze'])
        report=study.load((stage/'results/study.json').read_bytes())
        def cached(fn):
            memo={}
            def wrapper(*args):
                key=repr(args)
                if key not in memo:memo[key]=fn(*args)
                return memo[key]
            return wrapper
        hm.minimize=cached(hm.minimize)
        hm.ref.state=cached(hm.ref.state)
        baseline=audit.check(report,card,protocol,prior)
        assert baseline['status']=='PASS',baseline['errors']
        variants=[]
        bad=deepcopy(report);bad['global_phase_stability_certified']=True;variants.append(('false_global_certificate',bad))
        bad=deepcopy(report);r=bad['cases'][0]['candidate'];r['liquid_amounts_exact'][0]=str(F(r['liquid_amounts_exact'][0])+F(1,100000));variants.append(('component_amount_forged',bad))
        bad=deepcopy(report);bad['cases'][0]['candidate']['G_mix_over_RT_per_mol_feed']='1';variants.append(('Gibbs_value_forged',bad))
        bad=deepcopy(report);bad['cases'][0]['diagnostic_trials'].pop();variants.append(('diagnostic_composition_omitted',bad))
        bad=deepcopy(report);bad['cases'][0]['candidate']['liquid']['roots'].pop();variants.append(('physical_endpoint_root_omitted',bad))
        bad=deepcopy(report);bad['cases'].pop();variants.append(('exposed_case_omitted',bad))
        rows=[]
        for name,bad in variants:
            result=audit.check(bad,card,protocol,prior)
            assert result['status']=='FAIL' and result['errors'],name
            rows.append({'forgery':name,'denied':True,'errors':result['errors'][:12]})
        assert snapshot()==before
        exclusive('phase-equilibrium-forgeries.json',{'status':'PASS','denials':len(rows),'registered_forgeries':rows,
                  'pristine_baseline_checks':baseline['checks'],'canonical_outputs_modified':False,
                  'reference_cache':'Pristine independent minimizers and all-volume grid states evaluated,then memoized for variants.Exact balances,properties,Hessian finite differences,TPD,coverage and honesty rerun.'})
        print('PASS6 scientific forgeries denied')


if __name__=='__main__':
    main()
