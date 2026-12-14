"""Sealed source exchange, exclusive first captures and read-only byte replay."""
import argparse
from decimal import Decimal as D, localcontext
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'en02/cubic-gas-thermodynamics/1.0.0'
FILES = ('README.md','reference.md','parameters.json','source-contract.json','protocol.json',
         'eos.py','independent.py','study.py','tests/unit/test_eos.py','development.json',
         'sources/all_cubic_fluids.json','sources/CoolProp-LICENSE','sources/GeneralizedCubic.cpp')


def encoded(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(raw):
    def unique(pairs):
        answer = {}
        for k,v in pairs:
            if k in answer:
                raise ValueError('duplicate JSON key')
            answer[k] = v
        return answer
    def refuse(_):
        raise ValueError('nonfinite JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_constant=refuse)


def exclusive(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    raw = encoded(obj)
    if len(raw) > 2097152:
        raise ValueError('report budget exceeded')
    with path.open('xb') as stream:
        stream.write(raw)
    return sha(raw)


def sources():
    contract = load((HERE/'source-contract.json').read_bytes())
    allowed = {'gas-thermodynamics-v1','water-nonideality-v1'}
    for rel, record in contract['files'].items():
        p = Path(rel)
        if p.is_absolute() or '..' in p.parts or len(p.parts) < 3 or p.parts[0] != 'successors' or p.parts[1] not in allowed:
            raise ValueError('source path not owner-confined')
        target = (OWNER/p).resolve()
        if not target.is_relative_to(OWNER.resolve()):
            raise ValueError('source symlink escape')
        raw = target.read_bytes()
        if sha(raw) != record['sha256'] or len(raw) != record['bytes']:
            raise ValueError('source drift: '+rel)
    card = load((HERE/'parameters.json').read_bytes())
    raw_table = (HERE/'sources/all_cubic_fluids.json').read_bytes()
    if sha(raw_table) != card['source_sha256'] or hashlib.sha1(b'blob '+str(len(raw_table)).encode()+b'\0'+raw_table).hexdigest() != card['source_git_blob']:
        raise ValueError('provider table raw bytes differ')
    if sha((HERE/'sources/CoolProp-LICENSE').read_bytes()) != '9bf835333ef602af4cb19338b9f9d43671e174fa029b00280e9bdba6ea4719b2':
        raise ValueError('provider license bytes differ')
    formula = (HERE/'sources/GeneralizedCubic.cpp').read_bytes()
    if sha(formula) != '43879b30a5c9c635c2de88df5fb229915b95b93ce042bc9b3aaa4b2c2ed09e7f' or hashlib.sha1(b'blob '+str(len(formula)).encode()+b'\0'+formula).hexdigest() != '90858fdfe6dfcbd382ef1a1bc15150b1e0f93fc3':
        raise ValueError('provider formula source bytes differ')
    table = json.loads((HERE/'sources/all_cubic_fluids.json').read_bytes(),parse_float=str,parse_int=str)
    for name, row in card['species'].items():
        selected = [x for x in table if x['CAS'] == row['CAS']]
        if len(selected) != 1:
            raise ValueError('parameter identity differs')
        x = selected[0]
        for ours,theirs in [('Tc_K','Tc'),('pc_Pa','pc'),('acentric','acentric')]:
            if row[ours] != x[theirs]:
                raise ValueError('parameter transcription differs: '+name+'/'+ours)
    if card['R_J_mol_K'] != '8.31446261815324' or card['volume_translation_m3_mol'] != '0':
        raise ValueError('EOS convention differs')
    return contract, card


def checked(freeze_sha):
    raw = (HERE/'freeze.json').read_bytes()
    if sha(raw) != freeze_sha:
        raise ValueError('freeze digest differs')
    freeze = load(raw)
    if set(freeze['files']) != set(FILES) or freeze['version'] != VERSION:
        raise ValueError('freeze closure differs')
    for rel, h in freeze['files'].items():
        if sha((HERE/rel).read_bytes()) != h:
            raise ValueError('frozen source drift: '+rel)
    return sources()


def inputs(contract):
    if len(contract['ordered_ideal_cases']) != 18 or len(set(contract['ordered_ideal_cases'])) != 18 or not set(contract['ordered_ideal_cases']).issubset(contract['files']) or contract['water_study'] not in contract['files']:
        raise ValueError('source closure differs')
    old = [load((OWNER/rel).read_bytes()) for rel in contract['ordered_ideal_cases']]
    water = load((OWNER/contract['water_study']).read_bytes())
    if len(old) != 18 or len({x['case_id'] for x in old}) != 18 or len(water['cases']) != 9:
        raise ValueError('source counts differ')
    return old,water


def build(freeze_sha):
    import eos
    contract,card = checked(freeze_sha)
    old,water = inputs(contract)
    attempts = []
    for source in old:
        try:
            row = eos.reaction(source,card)
        except Exception as e:
            row = {'case_id':source['case_id'],'retained_failure':type(e).__name__+': '+str(e)}
        attempts.append(row)
    comparison = []
    with localcontext(eos.context()):
        for source in water['cases']:
            T = source['input']['temperature_K']
            p = str(D(source['input']['pressure_MPa'])*1000000)
            try:
                pr = eos.state(T,p,card['species']['H2O_g'])
                wr = source['output']['residual']; rt = D('.461526')*D(T)
                values = {'PR_Z':D(pr['Z']),'IF97_Z':D(source['output']['total']['z']),
                          'PR_g_RT':D(pr['ln_phi']),'IF97_g_RT':D(wr['g_kJ_kg'])/rt,
                          'PR_h_RT':D(pr['h_res_J_mol'])/(eos.R*D(T)),'IF97_h_RT':D(wr['h_kJ_kg'])/rt,
                          'PR_s_R':D(pr['s_res_J_mol_K'])/eos.R,'IF97_s_R':D(wr['s_kJ_kg_K'])/D('.461526')}
                values.update({'PR_minus_IF97_'+k:values['PR_'+k]-values['IF97_'+k] for k in ('Z','g_RT','h_RT','s_R')})
                comparison.append({'case_id':source['case_id'],**{k:eos.text(v) for k,v in values.items()}})
            except Exception as e:
                comparison.append({'case_id':source['case_id'],'retained_failure':type(e).__name__+': '+str(e)})
    checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'source_contract_sha256':sha((HERE/'source-contract.json').read_bytes()),
            'case_count':18,'cases':attempts,'water_comparison':comparison,
            'source_cases_reused':True,'independent_physical_confirmation':False,
            'reference':'NIST molar ideal chemical ledger + same-R PR pure-fluid residual only',
            'water_comparison_basis':'dimensionless residuals; IF97 absolute g/h/s never added to NIST',
            'limits':['model-form sensitivity, no accuracy calibration or uncertainty interval',
                      'pure separate reservoirs, no mixture, kinetics or dissociation',
                      'no installed pack, fuel-cell, propulsion or safety qualification'],
            'empirical_validation':False,'control_authority':'none'}


def audit(freeze_sha, study_sha):
    import independent
    contract,card = checked(freeze_sha)
    raw = (HERE/'results/study.json').read_bytes()
    if sha(raw) != study_sha:
        raise ValueError('first study digest differs')
    report = load(raw)
    if report['version'] != VERSION or report['freeze_sha256'] != freeze_sha or report['source_contract_sha256'] != sha((HERE/'source-contract.json').read_bytes()):
        raise ValueError('report identity differs')
    old,water = inputs(contract)
    protocol = load((HERE/'protocol.json').read_bytes())
    outcome = independent.check(report,old,water,card,protocol['numerical_tolerance'])
    checked(freeze_sha)
    return {'version':VERSION,'freeze_sha256':freeze_sha,'study_sha256':study_sha,**outcome}


def main():
    p = argparse.ArgumentParser()
    p.add_argument('action',choices=('seal','capture','replay','audit','audit-replay'))
    p.add_argument('--freeze-sha256')
    p.add_argument('--study-sha256')
    p.add_argument('--audit-sha256')
    a = p.parse_args()
    if a.action == 'seal':
        if (HERE/'results').exists():
            raise ValueError('cannot seal after outcome or claim')
        sources()
        print(exclusive(HERE/'freeze.json',{'version':VERSION,'files':{f:sha((HERE/f).read_bytes()) for f in FILES}}))
    elif a.action == 'capture':
        checked(a.freeze_sha256)
        exclusive(HERE/'results/first-attempt.json',{'version':VERSION,'freeze_sha256':a.freeze_sha256,'scheduled_reactions':18,'scheduled_water_comparisons':9})
        print(exclusive(HERE/'results/study.json',build(a.freeze_sha256)))
    elif a.action == 'replay':
        raw = (HERE/'results/study.json').read_bytes()
        if sha(raw) != a.study_sha256 or raw != encoded(build(a.freeze_sha256)):
            raise ValueError('first outcome replay differs')
        print('PASS exact primary report bytes '+sha(raw))
    elif a.action == 'audit':
        checked(a.freeze_sha256)
        exclusive(HERE/'results/first-audit-attempt.json',{'study_sha256':a.study_sha256,'freeze_sha256':a.freeze_sha256})
        report = audit(a.freeze_sha256,a.study_sha256)
        print(exclusive(HERE/'results/independent.json',report))
        return 0 if report['status'] == 'PASS' else 1
    else:
        raw = (HERE/'results/independent.json').read_bytes()
        if sha(raw) != a.audit_sha256 or raw != encoded(audit(a.freeze_sha256,a.study_sha256)):
            raise ValueError('first independent replay differs')
        print('PASS exact independent report bytes '+sha(raw))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
